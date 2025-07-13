#ifndef SENSOR_INIT_H
#define SENSOR_INIT_H

#include "driver/spi_master.h"
#include "driver/i2c.h"
#include "esp_err.h"
#include "I2C_driver.h"
#include "spi_driver.h"
#include "analog_driver.h"

bool init_all_sensors(spi_device_handle_t *spi_handle);

#endif