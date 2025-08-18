#include "plant_system.h"
#include "analog_driver.h"
#include "i2c_driver.h"  // For I2C functions and definitions
#include "spi_driver.h"  // For SPI functions and definitions

static const char *TAG = "PlantSystem";
esp_err_t plant_system_init(plant_system_t *system, uint8_t pump_gpio) {
    // Initialize ADC
    esp_err_t ret = soil_moist_driver_init();
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to initialize ADC");
        return ret;
    }

    // Initialize system
    system->num_plants = 0;
    system->pump_gpio = pump_gpio;
    
    // Initialize pump GPIO
    gpio_reset_pin(pump_gpio);
    gpio_set_direction(pump_gpio, GPIO_MODE_OUTPUT);
    gpio_set_level(pump_gpio, 0);
    
    // Create watering queue
    system->watering_queue = xQueueCreate(MAX_PLANTS, sizeof(plant_t *));
    if (!system->watering_queue) {
        ESP_LOGE(TAG, "Failed to create watering queue");
        return ESP_ERR_NO_MEM;
    }
    
    return ESP_OK;
}

esp_err_t plant_system_add_plant(plant_system_t *system, uint8_t plant_id, 
                               adc_channel_t moisture_channel, uint8_t valve_gpio,
                               float moisture_threshold, uint16_t watering_duration_ms) {
    if (system->num_plants >= MAX_PLANTS) {
        ESP_LOGE(TAG, "Max plants reached");
        return ESP_ERR_NO_MEM;
    }

    // Initialize ADC channel for this plant
    esp_err_t ret = soil_moist_driver_init_channel(moisture_channel);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "Failed to init ADC channel %d", moisture_channel);
        return ret;
    }

    // Configure the plant
    plant_t new_plant = {
        .plant_id = plant_id,
        .moisture_channel = moisture_channel,
        .valve_gpio = valve_gpio,
        .moisture_threshold = moisture_threshold,
        .watering_duration_ms = watering_duration_ms,
        .current_moisture = 100,
        .last_watered = 0
    };
    
    system->plants[system->num_plants++] = new_plant;
    
    // Initialize valve GPIO
    gpio_reset_pin(valve_gpio);
    gpio_set_direction(valve_gpio, GPIO_MODE_OUTPUT);
    gpio_set_level(valve_gpio, 0);
    
    ESP_LOGI(TAG, "Added plant %d (ADC CH%d, Valve GPIO%d)", 
            plant_id, moisture_channel, valve_gpio);
    return ESP_OK;
}

void read_all_soil_moisture(plant_system_t *system) {
    for (int i = 0; i < system->num_plants; i++) {
        plant_t *plant = &system->plants[i];
        float moisture;
        if (soil_moist_driver_read(plant->moisture_channel, &moisture) == ESP_OK) {
            plant->current_moisture = moisture;
            ESP_LOGI(TAG, "Plant %d moisture: %.1f%%", plant->plant_id, moisture);
        }
    }
}

void check_watering_needs(plant_system_t *system) {
    for (int i = 0; i < system->num_plants; i++) {
        plant_t *plant = &system->plants[i];
        if (plant->current_moisture < plant->moisture_threshold) {
            xQueueSend(system->watering_queue, &plant, portMAX_DELAY);
            ESP_LOGI(TAG, "Plant %d needs watering (%.1f%% < %.1f%%)", 
                    plant->plant_id, plant->current_moisture, plant->moisture_threshold);
        }
    }
}

static inline float filter_sensor_value(float new_value, float old_value) {
   
    return ALPHA_FILTER * new_value + (1.0f - ALPHA_FILTER) * old_value;
}


bool read_environment_sensors(plant_system_t* system, i2c_port_t i2c_port, spi_device_handle_t spi_handle) {
    uint8_t temp_data[3];  // Buffer for temperature (2 bytes + CRC if needed)
    uint8_t hum_data[3];   // Buffer for humidity (2 bytes + CRC if needed)

    // --- Read Temperature ---
    if (i2c_request_and_read(i2c_port, I2C_DEFAULT_ADDR, I2C_TEMP_CMD, temp_data, 3, 50) != ESP_OK) {
        ESP_LOGE(TAG, "I2C temperature read failed");
        return false;
    }
    uint16_t temp_raw = (temp_data[0] << 8) | temp_data[1];
    system->temp1 = -45.0f + 175.0f * (temp_raw / 65535.0f);

    // --- Read Humidity ---
    if (i2c_request_and_read(i2c_port, I2C_DEFAULT_ADDR, I2C_HUMID_CMD, hum_data, 3, 50) != ESP_OK) {
        ESP_LOGE(TAG, "I2C humidity read failed");
        return false;
    }
    uint16_t hum_raw = (hum_data[0] << 8) | hum_data[1];
    system->hum1 = 100.0f * (hum_raw / 65535.0f);

    // Read SPI sensor
    print_sensor_data(spi_handle);
    // print_sensor_data(spi_handle);
    float temp, hum;
    if (!bme680_read_sensor_data(spi_handle, &temp, &hum)) {
        ESP_LOGE(TAG, "SPI read failed");
        return false;
    }
    system->temp2 = filter_sensor_value(temp, system->temp2);
    ESP_LOGI(TAG, "SPI Sensor: New_Temp=%.1f°, Filtered_Temp=%.1f°C", temp, system->temp2);
    system->hum2 = filter_sensor_value(hum, system->hum2);
    ESP_LOGI(TAG, "SPI Sensor: New_Hum=%.1f%%, Filtered_Hum=%.1f%%", hum, system->hum2);
    ESP_LOGI(TAG, "SPI Sensor: Temp=%.1f°C, Hum=%.1f%%", temp, hum);
    return true;

    

}

void log_environment_data(plant_system_t* system) {
    ESP_LOGI(TAG, "Environment Data:");
    ESP_LOGI(TAG, "I2C Sensor: %.1f°C, %.1f%% RH", system->temp1, system->hum1);
    ESP_LOGI(TAG, "SPI Sensor: %.1f°C, %.1f%% RH", system->temp2, system->hum2);
}

void check_plants_moisture(plant_system_t *system) {
    for (int i = 0; i < system->num_plants; i++) {
        plant_t *plant = &system->plants[i];
        if (plant->current_moisture < plant->moisture_threshold) {
            xQueueSend(system->watering_queue, &plant, portMAX_DELAY);
            ESP_LOGI(TAG, "Plant %d needs watering (%.1f%% < %.1f%%)", 
                    plant->plant_id, plant->current_moisture, plant->moisture_threshold);
        }
    }
}

void water_queued_plants(plant_system_t *system) {
    plant_t *plants_to_water[MAX_PLANTS];
    TickType_t stop_times[MAX_PLANTS];
    bool valves_open[MAX_PLANTS] = {0};

    uint8_t count = 0;
    TickType_t latest_stop_time = 0;

    // Get all plants that need watering
    while (xQueueReceive(system->watering_queue, &plants_to_water[count], 0)) {
        TickType_t stop_time = xTaskGetTickCount() + pdMS_TO_TICKS(plants_to_water[count]->watering_duration_ms);
        stop_times[count] = stop_time;
        if (stop_time > latest_stop_time) {
            latest_stop_time = stop_time;
        }
        count++;
    }

    if (count == 0) return;

    // Start pump and open valves
    ESP_LOGI(TAG, "Watering %d plants", count);
    gpio_set_level(system->pump_gpio, 1);

    for (int i = 0; i < count; i++) {
        gpio_set_level(plants_to_water[i]->valve_gpio, 1);
        valves_open[i] = true;
        ESP_LOGI(TAG, "Opened valve for plant %d", plants_to_water[i]->plant_id);
    }

    // Monitor watering duration
    while (xTaskGetTickCount() < latest_stop_time) {
        TickType_t now = xTaskGetTickCount();

        for (int i = 0; i < count; i++) {
            if (valves_open[i] && now >= stop_times[i]) {
                gpio_set_level(plants_to_water[i]->valve_gpio, 0);
                plants_to_water[i]->last_watered = now;
                valves_open[i] = false;
                ESP_LOGI(TAG, "Closed valve for plant %d", plants_to_water[i]->plant_id);
            }
        }

        vTaskDelay(pdMS_TO_TICKS(50));  // avoid tight loop
    }

    // Final cleanup: ensure all valves are closed
    for (int i = 0; i < count; i++) {
        if (valves_open[i]) {
            gpio_set_level(plants_to_water[i]->valve_gpio, 0);
            plants_to_water[i]->last_watered = xTaskGetTickCount();
            ESP_LOGI(TAG, "Force-closed valve for plant %d", plants_to_water[i]->plant_id);
        }
    }

    gpio_set_level(system->pump_gpio, 0);
    ESP_LOGI(TAG, "Watering complete");
}


