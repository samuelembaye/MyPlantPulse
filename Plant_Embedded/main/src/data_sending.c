#include "data_sending.h"
#include "esp_log.h"
#include "esp_http_client.h"
#include <string.h>
#include "cJSON.h"
#include <math.h>

static const char *TAG = "DataSender";
static esp_http_client_handle_t client = NULL;
static char tb_url[256] = "http://thingsboard.cloud/api/v1/66SWoZ5EI5tCcMdiGmM9/telemetry";

void data_sender_cleanup(void) {
    if (client) {
        esp_http_client_cleanup(client);
        client = NULL;
        ESP_LOGI(TAG, "HTTP client cleaned up");
    }
}

void data_sender_configure(const char* url, const char* token) {
    data_sender_cleanup();
    snprintf(tb_url, sizeof(tb_url), "%s/api/v1/%s/telemetry", url, token);
    ESP_LOGI(TAG, "Configured for URL: %s", tb_url);
}

void data_sender_init(void) {
    if (client) {
        ESP_LOGW(TAG, "Data sender already initialized");
        return;
    }

    esp_http_client_config_t config = {
        .url = tb_url,
        .method = HTTP_METHOD_POST,
        .timeout_ms = 10000,
        .disable_auto_redirect = false,
        .max_redirection_count = 10,
    };

    client = esp_http_client_init(&config);
    if (!client) {
        ESP_LOGE(TAG, "Failed to initialize HTTP client");
        return;
    }

    esp_http_client_set_header(client, "Content-Type", "application/json");
    // esp_http_client_set_header(client, "Connection", "keep-alive");
    ESP_LOGI(TAG, "Data sender initialized");
}

static bool perform_http_request(const char* payload) {
    if (!client) {
        ESP_LOGE(TAG, "HTTP client not initialized");
        return false;
    }

    esp_http_client_set_post_field(client, payload, strlen(payload));
    esp_err_t err = esp_http_client_perform(client);

    if (err != ESP_OK) {
        ESP_LOGE(TAG, "HTTP request failed: %s", esp_err_to_name(err));
        data_sender_cleanup();
        return false;
    }

    int status = esp_http_client_get_status_code(client);
    data_sender_cleanup();

    if (status != 200) {
        ESP_LOGE(TAG, "HTTP Status: %d", status);
        return false;
    }
    return true;
}

bool send_telemetry(float temperature) {
    char payload[64];
    snprintf(payload, sizeof(payload), "{\"temperature\":%.1f}", temperature);
    return perform_http_request(payload);
}

bool send_multiple_telemetry(float temp, float humidity, int battery) {
    char payload[128];
    snprintf(payload, sizeof(payload), 
            "{\"temp\":%.1f,\"hum\":%.1f,\"batt\":%d}", 
            temp, humidity, battery);
    return perform_http_request(payload);
}

bool data_send_plant_system(plant_system_t *system) {
    if (!system || system->num_plants == 0) {
        ESP_LOGE(TAG, "Invalid system data");
        return false;
    }

    if (!client) {
        data_sender_init();
        if (!client) return false;
    }
    
    // Create JSON object
    cJSON *root = cJSON_CreateObject();
    if (!root) return false;
    
    // Add system information
    cJSON_AddNumberToObject(root, "num_plants", system->num_plants);
    
    // Add sensor data (temp/humidity)
    if (!isnan(system->temp1)) cJSON_AddNumberToObject(root, "temp1", system->temp1);
    if (!isnan(system->temp2)) cJSON_AddNumberToObject(root, "temp2", system->temp2);
    if (!isnan(system->hum1)) cJSON_AddNumberToObject(root, "hum1", system->hum1);
    if (!isnan(system->hum2)) cJSON_AddNumberToObject(root, "hum2", system->hum2);
    
    // Add plant moisture data with dynamic plant IDs
    for (size_t i = 0; i < system->num_plants; i++) {
        if (isnan(system->plants[i].current_moisture)) continue;
        
        // Use the actual plant ID instead of assuming i+1
        char key[32];  // Buffer for "moisture_plant_<ID>"
        snprintf(key, sizeof(key), "moisture_plant_%d", system->plants[i].plant_id);  // Assuming `id` is stored
        
        cJSON_AddNumberToObject(root, key, system->plants[i].current_moisture);
    }
    
    char *payload = cJSON_PrintUnformatted(root);
    bool result = perform_http_request(payload);
    
    cJSON_free(payload);
    cJSON_Delete(root);
    return result;
}

bool fetch_and_process_rpc(plant_system_t *system) {
    esp_http_client_config_t config = {
        .url = tb_url,
        .method = HTTP_METHOD_GET,
        .timeout_ms = 10000,
    };

    esp_http_client_handle_t rpc_client = esp_http_client_init(&config);
    if (!rpc_client) {
        ESP_LOGE("RPC", "Failed to init RPC client");
        return false;
    }

    esp_err_t err = esp_http_client_perform(rpc_client);
    if (err != ESP_OK) {
        ESP_LOGE("RPC", "HTTP GET failed: %s", esp_err_to_name(err));
        esp_http_client_cleanup(rpc_client);
        return false;
    }

    int len = esp_http_client_get_content_length(rpc_client);
    char *buffer = malloc(len + 1);
    if (buffer) {
        esp_http_client_read(rpc_client, buffer, len);
        buffer[len] = '\0';
        ESP_LOGI("RPC", "Received RPC: %s", buffer);

        cJSON *root = cJSON_Parse(buffer);
        if (root) {
            cJSON *method = cJSON_GetObjectItem(root, "method");
            cJSON *params = cJSON_GetObjectItem(root, "params");

            if (cJSON_IsString(method)) {
                if (strcmp(method->valuestring, "turnOnPump") == 0) {
                    ESP_LOGI("RPC", "Turning on pump");
                    pump_on(); // your plant_system pump control
                }
                else if (strcmp(method->valuestring, "waterPlant") == 0 && cJSON_IsNumber(params)) {
                    int plant_id = params->valueint;
                    ESP_LOGI("RPC", "Watering plant %d", plant_id);
                    water_specific_plant(system, plant_id);
                }
            }
            cJSON_Delete(root);
        }
        free(buffer);
    }

    esp_http_client_cleanup(rpc_client);
    return true;
}
