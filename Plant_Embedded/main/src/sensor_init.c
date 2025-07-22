#include "sensor_init.h"
#include "esp_log.h"
#include "freertos/task.h"
#include "I2C_driver.h"
#include "spi_driver.h"
#include "analog_driver.h"
#include "esp_log.h"
#include "freertos/task.h"

static const char *TAG = "SENSOR_INIT";
void wifi_http_init() {
   
    // 1. Storage Initialization
    ESP_ERROR_CHECK(nvs_flash_init());

    // 2. WiFi Setup
    wifi_init();
    scan_networks();
    connect_to_network();
    // 4. Data Sender Initialization
    while (true) {
        
        if (wifi_is_connected()) {
            ESP_LOGI(TAG, "WiFi is connected, initializing data sender...");
            data_sender_init();            
            ESP_LOGI(TAG, " initializing data sender wating...");
            vTaskDelay(pdMS_TO_TICKS(1000));
            break;
        }

        else {
            ESP_LOGW(TAG, "WiFi not connected, waiting...");
            vTaskDelay(pdMS_TO_TICKS(1000));
        }
    }

    // 3. Critical Network Wait (VERIFIED)
    if (!wait_for_network()) {
        ESP_LOGE(TAG, "Aborting - network failed");
        return; // Stop if network never comes up
    }

}

bool init_all_sensors(spi_device_handle_t *spi_handle) {
    // Initialize Analog
    if (analog_driver_init() != ESP_OK) {
        ESP_LOGE(TAG, "Analog initialization failed");
        return false;
    }
    
    if (analog_driver_init_channel(DEFAULT_ANALOG_CHANNEL) != ESP_OK) {
        ESP_LOGE(TAG, "Analog channel initialization failed");
        return false;
    }

    // Initialize I2C
    if (i2c_master_simple_init(I2C_NUM_0, I2C_SDA_GPIO, I2C_SCL_GPIO, 
                              I2C_CLK_SPEED, true) != ESP_OK) {
        ESP_LOGE(TAG, "I2C initialization failed");
        return false;
    }

    // Initialize SPI
    spi_config_t spi_cfg = {
        .host = PRIMARY_SPI_HOST,
        .mosi_pin = PRIMARY_MOSI_GPIO,
        .miso_pin = PRIMARY_MISO_GPIO,
        .sclk_pin = PRIMARY_SCLK_GPIO,
        .cs_pin = PRIMARY_CS_GPIO
    };

    if (spi_controller_init(&spi_cfg, spi_handle) != ESP_OK) {
        ESP_LOGE(TAG, "SPI initialization failed");
        return false;
    }

    // Initialize BME680
    if (!bme680_init(*spi_handle)) {
        ESP_LOGE(TAG, "BME680 initialization failed");
        return false;
    }

    // Initialize WiFi and HTTP
    wifi_http_init();
    
    ESP_LOGI(TAG, "All sensors initialized successfully");
    return true;
}

