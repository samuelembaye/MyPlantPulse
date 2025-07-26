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

esp_err_t soil_moist_driver_init(void);
esp_err_t soil_moist_driver_init_channel(adc_channel_t channel);
esp_err_t soil_moist_driver_read(adc_channel_t channel, float *value);
float moisture_raw_to_percent(uint16_t raw);

#endif // ANALOG_DRIVER_H
