#ifndef PLANT_SYSTEM_H
#define PLANT_SYSTEM_H

#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "driver/gpio.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_log.h"
#include "driver/spi_master.h"
#include "driver/i2c.h"
#include "I2C_driver.h"
#include "spi_driver.h"

#define PUMP_GPIO 9 
#define MAX_PLANTS 8

// Base plant structure containing all configurable and runtime fields
typedef struct {
    uint8_t plant_id;
    adc_channel_t moisture_channel;
    uint8_t valve_gpio;
    float moisture_threshold;      // Percentage (0-100)
    uint16_t watering_duration_ms; // Duration in milliseconds
    
    // Runtime-only fields
    float current_moisture;        // Current moisture percentage
    TickType_t last_watered;       // Last watering timestamp
} plant_t;

// Alias for initialization (contains only configuration fields)
typedef struct {
    uint8_t plant_id;
    adc_channel_t moisture_channel;
    uint8_t valve_gpio;
    float moisture_threshold;
    uint16_t watering_duration_ms;
} plant_config_t;

// Main plant system structure
typedef struct {
    plant_t plants[MAX_PLANTS];
    size_t num_plants;
    uint8_t pump_gpio;             // Main pump control GPIO
    adc_oneshot_unit_handle_t adc_handle;
    QueueHandle_t watering_queue;  // Queue for plants needing water
    float temp1;                   // I2C sensor temperature (°C)
    float temp2;                   // SPI sensor temperature (°C)
    float hum1;                    // I2C sensor humidity (%)
    float hum2;                    // SPI sensor humidity (%)
} plant_system_t;

// System initialization
esp_err_t plant_system_init(plant_system_t *system, uint8_t pump_gpio);

// Plant management
// esp_err_t plant_system_add_plant(plant_system_t *system, const plant_config_t *config);

esp_err_t plant_system_add_plant(plant_system_t *system, uint8_t plant_id, 
                               adc_channel_t moisture_channel, uint8_t valve_gpio,
                               float moisture_threshold, uint16_t watering_duration_ms);

// Sensor and watering functions
void read_all_soil_moisture(plant_system_t *system);
void check_plants_moisture(plant_system_t *system);
void water_queued_plants(plant_system_t *system);
void check_watering_needs(plant_system_t *system);
bool read_environment_sensors(plant_system_t* system, i2c_port_t i2c_port, spi_device_handle_t spi_handle);
void log_environment_data(plant_system_t* system);
#endif // PLANT_SYSTEM_H