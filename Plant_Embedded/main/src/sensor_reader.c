#include "sensor_reader.h"
#include "I2C_driver.h"
#include "spi_driver.h"
#include "analog_driver.h"
#include "esp_log.h"
#include "freertos/task.h"
#include <string.h>

static const char *TAG = "SENSOR_READER";
static sensor_history_t sensor_history = {0};

static void update_history_float(float *buffer, float new_value) {
    memmove(&buffer[0], &buffer[1], sizeof(float) * (SENSOR_HISTORY_SIZE - 1));
    buffer[SENSOR_HISTORY_SIZE - 1] = new_value;
}

static void update_history_uint16(uint16_t *buffer, uint16_t new_value) {
    memmove(&buffer[0], &buffer[1], sizeof(uint16_t) * (SENSOR_HISTORY_SIZE - 1));
    buffer[SENSOR_HISTORY_SIZE - 1] = new_value;
}

static bool read_i2c_sensor(float *temp, float *humidity) {
    uint8_t raw[3];
    bool success = false;

    if (i2c_request_and_read(I2C_NUM_0, I2C_DEFAULT_ADDR, I2C_TEMP_CMD, raw, 3, 50) == ESP_OK) {
        uint16_t val = ((uint16_t)raw[0] << 8) | (raw[1] & 0xFC);
        *temp = -46.85 + (175.72 * val / 65536.0);
        success = true;
    }

    if (i2c_request_and_read(I2C_NUM_0, I2C_DEFAULT_ADDR, I2C_HUMID_CMD, raw, 3, 50) == ESP_OK) {
        uint16_t val = ((uint16_t)raw[0] << 8) | (raw[1] & 0xFC);
        *humidity = -6.0 + (125.0 * val / 65536.0);
        success = true;
    }

    return success;
}

static void sensor_reading_task(void *arg) {
    spi_device_handle_t spi_handle = *(spi_device_handle_t *)arg;
    float temp1, hum1, temp2, hum2;
    uint16_t analog_value;
    bme680_calib_data calib;

    if (!bme680_read_calibration_data(spi_handle, &calib)) {
        ESP_LOGE(TAG, "Failed to read BME680 calibration");
        vTaskDelete(NULL);
        return;
    }

    sensor_history.initialized = true;
    ESP_LOGI(TAG, "Sensor reading started");

    while (1) {
        // Read I2C sensor
        if (read_i2c_sensor(&temp1, &hum1)) {
            update_history_float(sensor_history.temp_sensor1, temp1);
            update_history_float(sensor_history.humidity_sensor1, hum1);
        }

        // Read SPI sensor
        if (bme680_read_sensor_data(spi_handle, &temp2, &hum2)) {
            update_history_float(sensor_history.temp_sensor2, temp2);
            update_history_float(sensor_history.humidity_sensor2, hum2);
        }

        // Read analog sensor
        if (analog_driver_read(DEFAULT_ANALOG_CHANNEL, &analog_value) == ESP_OK) {
            update_history_uint16(sensor_history.analog_readings, moisture_raw_to_percent(analog_value));
        }

        sensor_history.index = (sensor_history.index + 1) % SENSOR_HISTORY_SIZE;
        vTaskDelay(pdMS_TO_TICKS(3000));
    }
}

void start_sensor_reading(spi_device_handle_t spi_handle) {
    xTaskCreate(sensor_reading_task, "sensor_reader", 4096, &spi_handle, 5, NULL);
}

bool get_sensor_history(sensor_history_t *history) {
    if (!sensor_history.initialized) {
        return false;
    }
    
    static portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
    portENTER_CRITICAL(&mux);
    memcpy(history, &sensor_history, sizeof(sensor_history_t));
    portEXIT_CRITICAL(&mux);
    
    return true;
}