#ifndef SENSOR_INIT_H
#define SENSOR_INIT_H

#include "driver/spi_master.h"
#include "driver/i2c.h"
#include "esp_err.h"
#include "nvs_flash.h"
#include "I2C_driver.h"
#include "spi_driver.h"
#include "wifi_communication.h"
#include "data_sending.h"

#include "freertos/task.h"
#include "esp_log.h"

bool init_all_sensors(spi_device_handle_t *spi_handle);

#endif