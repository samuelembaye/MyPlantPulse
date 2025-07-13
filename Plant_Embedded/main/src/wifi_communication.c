#include "wifi_communication.h"
#include "esp_crt_bundle.h"
#include "cJSON.h"
#include <string.h>

static const char *TAG = "WiFiComm";

void wifi_init_sta(const char* ssid, const char* password) {
    // Initialize Wi-Fi in STA mode
    esp_netif_init();
    esp_event_loop_create_default();
    esp_netif_create_default_wifi_sta();

    wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(esp_wifi_init(&cfg));

    // Configure Wi-Fi
    wifi_config_t wifi_config = {
        .sta = {
            .ssid = "",
            .password = "",
            .threshold.authmode = WIFI_AUTH_WPA3_PSK, // Prefer WPA3
        },
    };
    
    // Copy SSID and password (ensure they fit)
    strncpy((char*)wifi_config.sta.ssid, ssid, sizeof(wifi_config.sta.ssid));
    strncpy((char*)wifi_config.sta.password, password, sizeof(wifi_config.sta.password));

    // Fallback to WPA2 if WPA3 is not supported
    if (esp_wifi_set_config(ESP_IF_WIFI_STA, &wifi_config) != ESP_OK) {
        wifi_config.sta.threshold.authmode = WIFI_AUTH_WPA2_PSK;
        ESP_ERROR_CHECK(esp_wifi_set_config(ESP_IF_WIFI_STA, &wifi_config));
    }

    ESP_ERROR_CHECK(esp_wifi_set_mode(WIFI_MODE_STA));
    ESP_ERROR_CHECK(esp_wifi_start());
    ESP_ERROR_CHECK(esp_wifi_connect());
    
    ESP_LOGI(TAG, "WiFi initialized, connecting to %s...", ssid);
}

void https_post_sensor_data(const sensor_data_t* data, const char* url) {
    // Create JSON payload
    cJSON *root = cJSON_CreateObject();
    cJSON_AddNumberToObject(root, "temp1", data->temp1);
    cJSON_AddNumberToObject(root, "hum1", data->hum1);
    cJSON_AddNumberToObject(root, "temp2", data->temp2);
    cJSON_AddNumberToObject(root, "hum2", data->hum2);
    cJSON_AddNumberToObject(root, "soil_moist1", data->soil_moist1);
    cJSON_AddNumberToObject(root, "soil_moist2", data->soil_moist2);
    cJSON_AddNumberToObject(root, "soil_moist3", data->soil_moist3);

    char *post_data = cJSON_PrintUnformatted(root);
    cJSON_Delete(root);
    
    if (!post_data) {
        ESP_LOGE(TAG, "Failed to create JSON payload");
        return;
    }

    ESP_LOGI(TAG, "POST data: %s", post_data);

    // Configure HTTPS client
    esp_http_client_config_t config = {
        .url = url,
        .method = HTTP_METHOD_POST,
        .crt_bundle_attach = esp_crt_bundle_attach,
    };

    esp_http_client_handle_t client = esp_http_client_init(&config);
    esp_http_client_set_header(client, "Content-Type", "application/json");
    esp_http_client_set_post_field(client, post_data, strlen(post_data));

    // Execute request
    esp_err_t err = esp_http_client_perform(client);
    if (err == ESP_OK) {
        ESP_LOGI(TAG, "HTTPS POST Status = %d", esp_http_client_get_status_code(client));
    } else {
        ESP_LOGE(TAG, "HTTPS POST failed: %s", esp_err_to_name(err));
    }

    // Cleanup
    esp_http_client_cleanup(client);
    free(post_data);
}