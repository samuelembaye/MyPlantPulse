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


static const char *TAG = "Main";

spi_device_handle_t spi_handle;
// Task for sensor readings
void sensor_read_task(void *pvParameters) {
    plant_system_t *system = (plant_system_t *)pvParameters;
    while (1) {
        read_all_soil_moisture(system);
        read_environment_sensors(system, I2C_NUM_0, spi_handle);
        vTaskDelay(pdMS_TO_TICKS(60*1000));  // Yield between reads 60 seconds
    }
}

// Task for data transmission
void data_send_task(void *pvParameters) {
    plant_system_t *system = (plant_system_t *)pvParameters;
    while (1) {
        if (wifi_is_connected() && 
            esp_netif_is_netif_up(esp_netif_get_handle_from_ifkey("WIFI_STA_DEF"))) {
            if (data_send_plant_system(system)) {
                ESP_LOGI(TAG, "Data sent successfully");
            } else {
                ESP_LOGE(TAG, "Failed to send data");
            }
        }
        vTaskDelay(pdMS_TO_TICKS(60*1000));  // Send every 60 seconds
    }
}



void app_main(void) {
    plant_system_t system;
    plant_system_init(&system, PUMP_GPIO);

    if (!init_all_sensors(&spi_handle)) {
        ESP_LOGE("MAIN", "Sensor initialization failed");
        while(1) { vTaskDelay(1000); }
    }

    // start_sensor_reading(spi_handle);
    plant_system_add_plant(&system, 1, ADC_CHANNEL_4, 2, 30.0f, 2000);
    plant_system_add_plant(&system, 2, ADC_CHANNEL_5, 11, 40.0f, 2000); 
    plant_system_add_plant(&system, 3, ADC_CHANNEL_6, 10, 50.0f, 2000);

    // Create tasks (adjust stack sizes as needed)
        xTaskCreate(
            sensor_read_task,   // Task function
            "sensor_read",      // Task name
            4096,               // Stack size (bytes)
            &system,            // Pass system as parameter
            2,                  // Priority (higher = more urgent)
            NULL                // Task handle (optional)
        );

        xTaskCreate(
            data_send_task,
            "data_send",
            4096,
            &system,
            1,                  // Lower priority than sensor reads
            NULL
        );

        // Main loop now only handles network scans  
    static uint8_t scan_count = 0;
    while (1) {
        if (++scan_count >= 24) {  // Scan every 2 mins (24*5s)
            scan_networks();
            scan_count = 0;
        }
        vTaskDelay(pdMS_TO_TICKS(5000));  // 5-second delay
    }
    
}
