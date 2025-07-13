#include "analog_driver.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_log.h"
#include "esp_mac.h"          // For ESP-IDF 5.0+ compatibility

#define MAX_CHANNELS 8

static const char *TAG = "analog_driver";
static adc_oneshot_unit_handle_t adc_handle = NULL;
static bool channel_initialized[MAX_CHANNELS] = {false};

esp_err_t analog_driver_init(void) {
    if (adc_handle != NULL) return ESP_OK;  // Already initialized

    adc_oneshot_unit_init_cfg_t unit_cfg = {
        .unit_id = ADC_UNIT_1
    };
    return adc_oneshot_new_unit(&unit_cfg, &adc_handle);
}

esp_err_t analog_driver_init_channel(adc_channel_t channel) {
    if (adc_handle == NULL) {
        ESP_LOGE(TAG, "Call analog_driver_init() before initializing channels");
        return ESP_ERR_INVALID_STATE;
    }

    if (channel < 0 || channel >= MAX_CHANNELS) return ESP_ERR_INVALID_ARG;

    adc_oneshot_chan_cfg_t chan_cfg = {
        .bitwidth = ADC_BITWIDTH_DEFAULT,
        .atten = ADC_ATTEN_DB_12
    };

    esp_err_t err = adc_oneshot_config_channel(adc_handle, channel, &chan_cfg);
    if (err == ESP_OK) {
        channel_initialized[channel] = true;
    }

    return err;
}

esp_err_t analog_driver_read(adc_channel_t channel, uint16_t *value) {
    if (!adc_handle || !value) return ESP_ERR_INVALID_STATE;
    if (channel < 0 || channel >= MAX_CHANNELS || !channel_initialized[channel]) {
        ESP_LOGE(TAG, "ADC channel %d not initialized", channel);
        return ESP_ERR_INVALID_ARG;
    }

    int raw = 0;
    esp_err_t err = adc_oneshot_read(adc_handle, channel, &raw);
    if (err == ESP_OK) {
        *value = (uint16_t)raw;
    }
    return err;
}

float moisture_raw_to_percent(uint16_t raw) {
    float percent = 100.0f * (RAW_MAX - raw) / (RAW_MAX - RAW_MIN);
    if (percent > 100.0f) percent = 100.0f;
    if (percent < 0.0f) percent = 0.0f;
    return percent;
}