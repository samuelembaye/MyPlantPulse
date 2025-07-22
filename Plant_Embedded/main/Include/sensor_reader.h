#ifndef SENSOR_READER_H
#define SENSOR_READER_H

#include "sdkconfig.h"        // For CONFIG_* definitions
#include <stdbool.h>
#include <string.h>
#include "driver/spi_master.h"
#include "esp_log.h"
#include "freertos/task.h"
#include "freertos/FreeRTOS.h"
#include "esp_log.h"          // For ESP_LOGE and other logging functions
#include "esp_mac.h"          // For ESP-IDF 5.0+ compatibility

#include "i2c_driver.h"  // For i2c_request_and_read()
#include "spi_driver.h"  // For bme680 functions
#include "sensor_init.h"  // For sensor initialization function
#include "analog_driver.h" // For analog sensor functions

#define SENSOR_HISTORY_SIZE 10

typedef struct {
    float temp_sensor1[SENSOR_HISTORY_SIZE];
    float humidity_sensor1[SENSOR_HISTORY_SIZE];
    float temp_sensor2[SENSOR_HISTORY_SIZE];
    float humidity_sensor2[SENSOR_HISTORY_SIZE];
    uint16_t analog_readings[SENSOR_HISTORY_SIZE]; // Analog readings
    uint8_t index;
    bool initialized;
} sensor_history_t;

void start_sensor_reading(spi_device_handle_t spi_handle);
bool get_sensor_history(sensor_history_t *history);

#endif