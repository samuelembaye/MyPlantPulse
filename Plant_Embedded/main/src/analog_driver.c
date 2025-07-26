#include "analog_driver.h"
#include "esp_mac.h"          // For ESP-IDF 5.0+ compatibility
#include "esp_adc/adc_oneshot.h"
#include "esp_log.h"

// #define ANALOG_MAX_CHANNELS 8

static const char *TAG = "analog_driver";
static adc_oneshot_unit_handle_t adc_handle = NULL;
static bool channel_initialized[ANALOG_MAX_CHANNELS] = {false};


esp_err_t soil_moist_driver_init(void) {
    if (adc_handle != NULL) {
        ESP_LOGW(TAG, "ADC already initialized");
        return ESP_OK;  // Idempotent - ok to call multiple times
    }

    adc_oneshot_unit_init_cfg_t unit_cfg = {
        .unit_id = ADC_UNIT_1,
        .ulp_mode = ADC_ULP_MODE_DISABLE  // Explicitly disabled unless needed
    };

    esp_err_t ret = adc_oneshot_new_unit(&unit_cfg, &adc_handle);
    if (ret != ESP_OK) {
        ESP_LOGE(TAG, "ADC init failed (0x%x)", ret);
        adc_handle = NULL;  // Ensure handle remains NULL on failure
        return ret;
    }

    ESP_LOGI(TAG, "ADC Unit 1 initialized");
    return ESP_OK;
}


esp_err_t soil_moist_driver_init_channel(adc_channel_t channel) 
{
    // Validate ADC unit initialization
    if (adc_handle == NULL) {
        ESP_LOGE(TAG, "ADC unit not initialized. Call soil_moist_driver_init() first");
        return ESP_ERR_INVALID_STATE;
    }

    // Validate channel number
    if (channel < 0 || channel >= ANALOG_MAX_CHANNELS) {
        ESP_LOGE(TAG, "Invalid channel %d (max %d)", channel, ANALOG_MAX_CHANNELS-1);
        return ESP_ERR_INVALID_ARG;
    }

    // Check if channel already initialized
    if (channel_initialized[channel]) {
        ESP_LOGW(TAG, "Channel %d already initialized", channel);
        return ESP_OK;
    }

    // Channel configuration
    adc_oneshot_chan_cfg_t chan_cfg = {
        .bitwidth = ADC_BITWIDTH_12,       // Explicit 12-bit resolution
        .atten = ADC_ATTEN_DB_12                // Recommended for most soil sensors
    };

    // Configure channel
    esp_err_t err = adc_oneshot_config_channel(adc_handle, channel, &chan_cfg);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "Failed to configure channel %d (err: 0x%x)", channel, err);
        return err;
    }

    channel_initialized[channel] = true;
    ESP_LOGD(TAG, "Successfully initialized channel %d", channel);
    return ESP_OK;
}

float moisture_raw_to_percent(uint16_t raw) {
    float percent = 100.0f * (RAW_MAX - raw) / (RAW_MAX - RAW_MIN);
    if (percent > 100.0f) percent = 100.0f;
    if (percent < 0.0f) percent = 0.0f;
    return percent;
}

esp_err_t soil_moist_driver_read(adc_channel_t channel, float *value) {
    int raw;
    if (!adc_handle || !value) return ESP_ERR_INVALID_STATE;
    if (channel < 0 || channel >= ANALOG_MAX_CHANNELS || !channel_initialized[channel]) {
        ESP_LOGE(TAG, "ADC channel %d not initialized", channel);
        return ESP_ERR_INVALID_ARG;
    }

    esp_err_t err = adc_oneshot_read(adc_handle, channel, &raw);
    if (err == ESP_OK) {
        *value = moisture_raw_to_percent(raw);
    }
    return err;
}

