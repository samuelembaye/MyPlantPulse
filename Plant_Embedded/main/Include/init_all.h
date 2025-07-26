#ifndef INIT_ALL_H
#define INIT_ALL_H

#include "plant_system.h"
#include "wifi_communication.h"
#include "I2C_driver.h"
#include "spi_driver.h"
#include "analog_driver.h"
#include "data_sending.h"
#include "driver/spi_master.h"
#include "driver/i2c.h"

typedef enum {
    INIT_SUCCESS = 0,
    INIT_INVALID_PARAM,
    INIT_WIFI_FAILED,
    INIT_SENDER_FAILED,
    INIT_PLANT_SYSTEM_FAILED,
    INIT_VERIFICATION_FAILED
} init_status_t;

typedef struct {
    // Subsystem handles
    plant_system_t plant_system;
    wifi_config_t wifi_config;
    data_sender_config_t sender_config;
    
    // Initialization flags
    bool wifi_initialized;
    bool sender_initialized;
    bool plant_system_initialized;
} system_handle_t;

init_status_t init_all_systems(system_handle_t* sys_handle);
void deinit_all_systems(system_handle_t* sys_handle);

#endif // INIT_ALL_H