#ifndef ANALOG_DRIVER_H
#define ANALOG_DRIVER_H

#include "sdkconfig.h" 
#include <stdint.h>
#include "esp_err.h"
// #include "driver/adc.h"
// Use the new ones:
#include "esp_adc/adc_oneshot.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h" 

// Analog Configuration
#define ANALOG_MAX_CHANNELS    8
#define DEFAULT_ANALOG_CHANNEL ADC_CHANNEL_0  //  if ADC1
#define ANALOG_ATTENUATION     ADC_ATTEN_DB_12
#define ANALOG_BITWIDTH        ADC_BITWIDTH_DEFAULT

#define  RAW_MAX  3296
#define  RAW_MIN  1104
/**
 * @brief Initializes the soil moisture driver and ADC calibration.
 *
 * This function sets up the ADC configuration and prepares the system
 * for reading soil moisture values from multiple channels.
 *
 * @return ESP_OK on success, or an error code on failure.
 */
esp_err_t soil_moist_driver_init(void);
/**
 * @brief Initializes a specific ADC channel for soil moisture readings.
 *
 * This function enables and prepares the given ADC channel.
 *
 * @param[in] channel The ADC channel to initialize.
 * @return ESP_OK on success, or an error code on failure.
 */
esp_err_t soil_moist_driver_init_channel(adc_channel_t channel);

/**
 * @brief Reads and returns the soil moisture level from a specific ADC channel.
 *
 * Performs a calibrated ADC read and returns the result as a float (0.0–100.0%).
 *
 * @param[in]  channel The ADC channel to read from.
 * @param[out] value   Pointer to the float where the moisture percentage will be stored.
 * @return ESP_OK on success, or an error code on failure.
 */
esp_err_t soil_moist_driver_read(adc_channel_t channel, float *value);

/**
 * @brief Converts a raw ADC value to a percentage-based soil moisture value.
 *
 * Uses predefined RAW_MIN and RAW_MAX values to scale the result.
 *
 * @param[in] raw The raw ADC value (typically between RAW_MIN and RAW_MAX).
 * @return The corresponding moisture percentage (0.0–100.0).
 */
float moisture_raw_to_percent(uint16_t raw);

#endif // ANALOG_DRIVER_H
