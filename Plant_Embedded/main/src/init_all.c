#include "init_all.h"
#include "esp_log.h"
#include "freertos/task.h"
#include <string.h>

static const char *TAG = "SystemInit";

static esp_err_t init_spi_peripheral(system_handle_t* sys_handle, const system_config_t* config) {
    spi_bus_config_t buscfg = {
        .mosi_io_num = config->spi_config.mosi_gpio,
        .miso_io_num = config->spi_config.miso_gpio,
        .sclk_io_num = config->spi_config.sclk_gpio,
        .quadwp_io_num = -1,
        .quadhd_io_num = -1,
        .max_transfer_sz = 4096
    };

    spi_device_interface_config_t devcfg = {
        .clock_speed_hz = 1*1000*1000,
        .mode = 0,
        .spics_io_num = config->spi_config.cs_gpio,
        .queue_size = 7
    };

    ESP_ERROR_CHECK(spi_bus_initialize(config->spi_config.host, &buscfg, SPI_DMA_CH_AUTO));
    ESP_ERROR_CHECK(spi_bus_add_device(config->spi_config.host, &devcfg, &sys_handle->spi_handle));

    if (!bme680_init(sys_handle->spi_handle)) {
        ESP_LOGE(TAG, "BME680 init failed");
        return ESP_FAIL;
    }

    sys_handle->state.spi_initialized = true;
    return ESP_OK;
}

static esp_err_t init_network_stack(system_handle_t* sys_handle, const system_config_t* config) {
    esp_err_t ret = nvs_flash_init();
    if (ret == ESP_ERR_NVS_NO_FREE_PAGES || ret == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_ERROR_CHECK(nvs_flash_erase());
        ret = nvs_flash_init();
    }
    ESP_ERROR_CHECK(ret);

    wifi_init(&config->wifi_config);
    
    if (!wait_for_connection(30000)) {
        ESP_LOGE(TAG, "WiFi connection failed");
        return ESP_FAIL;
    }

    if (!data_sender_init(&config->sender_config)) {
        ESP_LOGE(TAG, "Data sender init failed");
        return ESP_FAIL;
    }

    sys_handle->state.wifi_initialized = true;
    sys_handle->state.sender_initialized = true;
    return ESP_OK;
}

init_status_t init_all_systems(system_handle_t* sys_handle, const system_config_t* config) {
    if (!sys_handle || !config) return INIT_INVALID_PARAM;

    memset(sys_handle, 0, sizeof(system_handle_t));

    if (init_spi_peripheral(sys_handle, config) != ESP_OK) {
        return INIT_SENSOR_FAILED;
    }

    if (init_network_stack(sys_handle, config) != ESP_OK) {
        deinit_all_systems(sys_handle);
        return INIT_WIFI_FAILED;
    }

    if (plant_system_init(&sys_handle->plant_system, config->plant_config.pump_gpio,
                         config->plant_config.watering_duration_ms) != ESP_OK) {
        deinit_all_systems(sys_handle);
        return INIT_PLANT_SYSTEM_FAILED;
    }

    sys_handle->state.plant_system_initialized = true;
    ESP_LOGI(TAG, "All systems initialized");
    return INIT_SUCCESS;
}

void deinit_all_systems(system_handle_t* sys_handle) {
    if (!sys_handle) return;

    if (sys_handle->state.plant_system_initialized) {
        plant_system_deinit(&sys_handle->plant_system);
    }

    if (sys_handle->state.sender_initialized) {
        data_sender_cleanup();
    }

    if (sys_handle->state.wifi_initialized) {
        wifi_disconnect();
    }

    if (sys_handle->state.spi_initialized) {
        spi_bus_remove_device(sys_handle->spi_handle);
        spi_bus_free(PRIMARY_SPI_HOST);
    }

    memset(sys_handle, 0, sizeof(system_handle_t));
}

bool system_is_initialized(const system_handle_t* sys_handle) {
    return sys_handle && sys_handle->state.wifi_initialized 
           && sys_handle->state.spi_initialized
           && sys_handle->state.sender_initialized
           && sys_handle->state.plant_system_initialized;
}