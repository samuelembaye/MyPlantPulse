#include "sdkconfig.h" 
#include "sensor_init.h"
#include "sensor_reader.h"
#include "I2C_driver.h"
#include "spi_driver.h"
#include "analog_driver.h"
#include "wifi_communication.h"
#include "data_sending.h"
#include "plant_system.h"

#include "nvs_flash.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_log.h"          // For ESP_LOGE and other logging functions
#include "esp_mac.h"          // For ESP-IDF 5.0+ compatibility
#include "esp_netif.h"
#include <netdb.h>  // Add this for getaddrinfo/freeaddrinfo



// === Task Timing Configuration ===
#define SOIL_READ_INTERVAL_MS         ( 30000)    // 10 minutes
#define DATA_SEND_INTERVAL_MS         (30000)   // 10 minutes  
#define MOISTURE_CHECK_INTERVAL_MS    (30* 60* 1000)    // 30 minutes
#define WATERING_INTERVAL_MS          (60* 60*1000)     // 1 hour


static const char *TAG = "Main";
plant_system_t plant_sys;


spi_device_handle_t spi_handle;
// Task for sensor readings
void sensor_read_task(void *pvParameters) {
    plant_system_t *plant_sys = (plant_system_t *)pvParameters;
    while (1) {
        if (!bme680_read_calibration_data(spi_handle, &g_calib)) {
            ESP_LOGE(TAG, "Calibration read failed");
        }
        read_all_soil_moisture(plant_sys);
        read_environment_sensors(plant_sys, I2C_NUM_0, spi_handle);
        vTaskDelay(pdMS_TO_TICKS(SOIL_READ_INTERVAL_MS));  // Yield between reads
    }
}

// Task for data transmission
void data_send_task(void *pvParameters) {
    plant_system_t *plant_sys = (plant_system_t *)pvParameters;
    while (1) {
        bool wifi_connected = wifi_is_connected();
        esp_netif_t *netif = esp_netif_get_handle_from_ifkey("WIFI_STA_DEF");
        bool netif_up = netif ? esp_netif_is_netif_up(netif) : false;

        ESP_LOGI(TAG, "WiFi connected: %d, Netif up: %d", wifi_connected, netif_up);

        if (wifi_connected && netif_up) {
            ESP_LOGI(TAG, "Sending plant system data...");
            if (data_send_plant_system(plant_sys)) {
                ESP_LOGI(TAG, "Data sent successfully");
            } else {
                ESP_LOGE(TAG, "Failed to send data");
            }
        } else {
            ESP_LOGW(TAG, "WiFi not connected or netif down, skipping send");
        }

        vTaskDelay(pdMS_TO_TICKS(DATA_SEND_INTERVAL_MS));  // Yield between sends
    }
}

// Task for checking plant moisture and watering

void check_plants_moisture_task(void *pvParameters) {
    plant_system_t *plant_sys = (plant_system_t *)pvParameters;
    while(1){
        
        check_plants_moisture(plant_sys);
        vTaskDelay(pdMS_TO_TICKS(MOISTURE_CHECK_INTERVAL_MS));  // Check every hour

    }
}

// Watering Task
void water_plants_task(void *pvParameters) {
    plant_system_t *plant_sys = (plant_system_t *)pvParameters;
    while(1){
        water_queued_plants(plant_sys);
        vTaskDelay(pdMS_TO_TICKS(WATERING_INTERVAL_MS));  // Water every 12 hours
    }
}

// RPC Task
void rpc_task(void *pvParameters) {
    plant_system_t *plant_sys = (plant_system_t *)pvParameters;
    while (1) {
        fetch_and_process_rpc(plant_sys);
        vTaskDelay(pdMS_TO_TICKS(5000)); // poll every 5 seconds
    }
}

void app_main(void) {


    if(plant_system_init(&plant_sys, PUMP_GPIO) != ESP_OK) {
        ESP_LOGE(TAG, "Failed to initialize plant system");
        
    }

    // start_sensor_reading(spi_handle);
   esp_err_t ret;

    ret = plant_system_add_plant(&plant_sys, 1, ADC_CHANNEL_4, 2, 30.0f, 10000);
    if (ret != ESP_OK) ESP_LOGE(TAG, "Failed to add plant 1");

    ret = plant_system_add_plant(&plant_sys, 2, ADC_CHANNEL_5, 10, 40.0f, 10000);
    if (ret != ESP_OK) ESP_LOGE(TAG, "Failed to add plant 2");

    ret = plant_system_add_plant(&plant_sys, 3, ADC_CHANNEL_6, 11, 50.0f, 10000);
    if (ret != ESP_OK) ESP_LOGE(TAG, "Failed to add plant 3");
    ESP_LOGI(TAG, "Added %d plants", plant_sys.num_plants);

    if (!init_all_sensors(&spi_handle)) {
        ESP_LOGE("MAIN", "Sensor initialization failed");
        while(1) { vTaskDelay(1000); }
    }

    ESP_LOGI(TAG, "System has %d plants", plant_sys.num_plants);
    for (int i = 0; i < plant_sys.num_plants; i++) {
        plant_t *p = &plant_sys.plants[i];
        ESP_LOGI(TAG, "Plant %d: ID %d, Valve GPIO %d, Moisture threshold %.2f",
                i, p->plant_id, p->valve_gpio, p->moisture_threshold);
    }
    

    // Create tasks (adjust stack sizes as needed)
    xTaskCreate(sensor_read_task, "sensor_read", 4096, &plant_sys, 2, NULL);
    xTaskCreate(data_send_task, "data_send", 4096, &plant_sys, 1, NULL);
    xTaskCreate(check_plants_moisture_task, "check_moisture", 2048, &plant_sys, 1, NULL);
    xTaskCreate(water_plants_task, "water_plants", 4096, &plant_sys, 5, NULL);
    xTaskCreate(rpc_task, "rpc_task", 4096, &plant_sys, 1, NULL);


    
}
