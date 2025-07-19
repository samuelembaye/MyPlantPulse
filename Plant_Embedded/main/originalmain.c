#include "sdkconfig.h" 
#include "sensor_init.h"
#include "sensor_reader.h"
#include "I2C_driver.h"
#include "spi_driver.h"
#include "freertos/task.h"
#include "esp_log.h"          // For ESP_LOGE and other logging functions
#include "esp_mac.h"          // For ESP-IDF 5.0+ compatibility
// #include "sdkconfig.h"        // For CONFIG_* definitions

void app_main(void) {
    spi_device_handle_t spi_handle;
    

    
    if (!init_all_sensors(&spi_handle)) {
        ESP_LOGE("MAIN", "Sensor initialization failed");
        while(1) { vTaskDelay(1000); }
    }

    start_sensor_reading(spi_handle);

    while (1) {
        sensor_history_t history;
        if (get_sensor_history(&history)) {
            ESP_LOGI("MAIN", "Latest Readings:");
            ESP_LOGI("MAIN", "I2C Temp: %.2f°C, Humidity: %.2f%%", 
                    history.temp_sensor1[SENSOR_HISTORY_SIZE-1], 
                    history.humidity_sensor1[SENSOR_HISTORY_SIZE-1]);
            ESP_LOGI("MAIN", "SPI Temp: %.2f°C, Humidity: %.2f%%", 
                    history.temp_sensor2[SENSOR_HISTORY_SIZE-1], 
                    history.humidity_sensor2[SENSOR_HISTORY_SIZE-1]);
            ESP_LOGI("MAIN", "analog soil moist: %.2hu,", history.analog_readings[SENSOR_HISTORY_SIZE-1]  );
        }
        vTaskDelay(pdMS_TO_TICKS(5000));
    }
}