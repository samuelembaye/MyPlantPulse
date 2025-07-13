#include "spi_driver.h"
#include "esp_log.h"
#include "esp_check.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

static const char *TAG = "SPI_DRIVER";

// === Internal ===
static bme680_calib_data g_calib;
static int32_t t_fine;

// === SPI Init ===
esp_err_t spi_controller_init(const spi_config_t *config, spi_device_handle_t *handle) {
    ESP_RETURN_ON_FALSE(config && handle, ESP_ERR_INVALID_ARG, TAG, "Invalid parameters");

    spi_bus_config_t buscfg = {
        .mosi_io_num = config->mosi_pin,
        .miso_io_num = config->miso_pin,
        .sclk_io_num = config->sclk_pin,
        .quadwp_io_num = -1,
        .quadhd_io_num = -1,
        .max_transfer_sz = 4096,
        .flags = SPICOMMON_BUSFLAG_MASTER
    };

    spi_device_interface_config_t devcfg = {
        .clock_speed_hz = 1 * 1000 * 1000,
        .mode = 0,
        .spics_io_num = config->cs_pin,
        .queue_size = 7,
        .flags = 0,
        .command_bits = 8,
    };

    ESP_RETURN_ON_ERROR(spi_bus_initialize(config->host, &buscfg, SPI_DMA_CH_AUTO), TAG, "Bus init failed");
    ESP_RETURN_ON_ERROR(spi_bus_add_device(config->host, &devcfg, handle), TAG, "Device add failed");

    ESP_LOGI(TAG, "SPI initialized successfully");
    return ESP_OK;
}

esp_err_t spi_deinit(spi_host_device_t host) {
    return spi_bus_free(host);
}

// === SPI Helpers ===
esp_err_t spi_write_register(spi_device_handle_t handle, uint8_t reg_addr, const uint8_t *data, size_t len) {
    spi_transaction_t t = {
        .flags = (len <= 4) ? SPI_TRANS_USE_TXDATA : 0,
        .cmd = reg_addr & 0x7F,
        .length = len * 8,
        .tx_buffer = (len <= 4) ? NULL : data,
    };
    if (len <= 4) memcpy(t.tx_data, data, len);
    return spi_device_transmit(handle, &t);
}

esp_err_t spi_read_registers(spi_device_handle_t handle, uint8_t reg_addr, uint8_t *buffer, size_t len) {
    spi_transaction_t t = {
        .flags = (len <= 4) ? SPI_TRANS_USE_RXDATA : 0,
        .cmd = reg_addr | 0x80,
        .length = len * 8,
        .rx_buffer = (len <= 4) ? NULL : buffer,
    };

    esp_err_t ret = spi_device_transmit(handle, &t);
    if (ret == ESP_OK && len <= 4) memcpy(buffer, t.rx_data, len);
    return ret;
}

// === BME680 Init ===
bool bme680_init(spi_device_handle_t handle) {
    uint8_t chip_id;
    vTaskDelay(pdMS_TO_TICKS(100));

    if (spi_read_registers(handle, BME680_REG_CHIP_ID, &chip_id, 1) != ESP_OK) {
        ESP_LOGE(TAG, "Failed to read chip ID");
        return false;
    }

    ESP_LOGI(TAG, "Chip ID: 0x%02X", chip_id);
    if (chip_id != 0x61) {
        ESP_LOGE(TAG, "Invalid chip ID (expected 0x61)");
        return false;
    }

    uint8_t reset_cmd = 0xB6;
    if (spi_write_register(handle, BME680_REG_RESET, &reset_cmd, 1) != ESP_OK) {
        ESP_LOGE(TAG, "Reset failed");
        return false;
    }
    vTaskDelay(pdMS_TO_TICKS(100));

    if (!bme680_read_calibration_data(handle, &g_calib)) {
        ESP_LOGE(TAG, "Calibration read failed");
        return false;
    }

    return true;
}

// === BME680 Calibration Read ===
bool bme680_read_calibration_data(spi_device_handle_t handle, bme680_calib_data *calib) {
    uint8_t buf1[25];
    if (spi_read_registers(handle, 0x89, buf1, sizeof(buf1)) != ESP_OK) {
        ESP_LOGE(TAG, "Failed to read calibration block 1");
        return false;
    }

    calib->par_t2 = (int16_t)((buf1[1] << 8) | buf1[0]);
    calib->par_t3 = (int8_t)buf1[2];
    calib->par_t1 = (uint16_t)((buf1[34 - 0x89] << 8) | buf1[33 - 0x89]);

    uint8_t buf2[7];
    if (spi_read_registers(handle, 0xE1, buf2, sizeof(buf2)) != ESP_OK) {
        ESP_LOGE(TAG, "Failed to read humidity calibration");
        return false;
    }

    calib->par_h1 = (buf2[1] << 4) | (buf2[0] & 0x0F);
    calib->par_h2 = (buf2[0] << 4) | (buf2[1] >> 4);
    calib->par_h3 = (int8_t)buf2[2];

    return true;
}

// === Sensor Read & Compensation ===
bool bme680_read_sensor_data(spi_device_handle_t handle, float *temperature, float *humidity) {
    uint8_t status;
    uint8_t raw_data[8];

    // Start forced measurement
    uint8_t ctrl_meas = (0x01 << 5) | (0x01 << 2) | 0x01;
    if (spi_write_register(handle, BME680_REG_CTRL_MEAS, &ctrl_meas, 1) != ESP_OK) {
        ESP_LOGE(TAG, "Failed to trigger measurement");
        return false;
    }

    // Wait for data ready
    int attempts = 0;
    do {
        vTaskDelay(pdMS_TO_TICKS(20));
        if (spi_read_registers(handle, BME680_REG_STATUS, &status, 1) != ESP_OK) {
            ESP_LOGE(TAG, "Status read failed");
            return false;
        }

        if (!(status & 0x20) && !(status & 0x08)) break;
        if (++attempts > 50) {
            ESP_LOGE(TAG, "Measurement timeout. Status: 0x%02X", status);
            return false;
        }
    } while (1);

    // Read raw data
    if (spi_read_registers(handle, BME680_REG_PRESS_MSB, raw_data, 8) != ESP_OK) {
        ESP_LOGE(TAG, "Failed to read sensor data");
        return false;
    }

    int32_t temp_raw = ((int32_t)raw_data[3] << 12) | ((int32_t)raw_data[4] << 4) | ((raw_data[5] >> 4) & 0x0F);
    int32_t humid_raw = ((int32_t)raw_data[6] << 8) | raw_data[7];

    // --- Temperature compensation ---
    float var1 = (((float)temp_raw) / 16384.0f - ((float)g_calib.par_t1) / 1024.0f) * ((float)g_calib.par_t2);
    float var2 = ((((float)temp_raw) / 131072.0f - ((float)g_calib.par_t1) / 8192.0f) *
                 (((float)temp_raw) / 131072.0f - ((float)g_calib.par_t1) / 8192.0f)) *
                 ((float)g_calib.par_t3 * 16.0f);

    t_fine = (int32_t)(var1 + var2);
    *temperature = (var1 + var2) / 5120.0f;

    // --- Humidity compensation (simplified) ---
    float temp_comp = ((float)t_fine) / 5120.0f;
    float hum_lin = ((float)humid_raw) - ((float)g_calib.par_h1 * 16.0f) -
                    (((float)g_calib.par_h3) / 2.0f * temp_comp);
    hum_lin = hum_lin * ((float)g_calib.par_h2) / 262144.0f;
    *humidity = hum_lin;

    if (*humidity > 100.0f) *humidity = 100.0f;
    if (*humidity < 0.0f) *humidity = 0.0f;

    return true;
}

// === Debug ===
void spi_test_gpio(gpio_num_t pin) {
    gpio_reset_pin(pin);
    gpio_set_direction(pin, GPIO_MODE_OUTPUT);

    ESP_LOGI(TAG, "Testing GPIO%d", pin);
    for (int i = 0; i < 3; i++) {
        gpio_set_level(pin, 1);
        ESP_LOGI(TAG, "  HIGH - Voltage: %.1fV", gpio_get_level(pin) * 3.3);
        vTaskDelay(pdMS_TO_TICKS(200));
        gpio_set_level(pin, 0);
        ESP_LOGI(TAG, "  LOW - Voltage: %.1fV", gpio_get_level(pin) * 3.3);
        vTaskDelay(pdMS_TO_TICKS(200));
    }
    gpio_reset_pin(pin);
}

void spi_print_config(const spi_config_t *config) {
    ESP_LOGI(TAG, "SPI Configuration:");
    ESP_LOGI(TAG, "  Host: %s", config->host == SPI1_HOST ? "SPI1" :
                                config->host == SPI2_HOST ? "SPI2" : "SPI3");
    ESP_LOGI(TAG, "  MOSI: GPIO%d", config->mosi_pin);
    ESP_LOGI(TAG, "  MISO: GPIO%d", config->miso_pin);
    ESP_LOGI(TAG, "  SCLK: GPIO%d", config->sclk_pin);
    ESP_LOGI(TAG, "  CS:   GPIO%d", config->cs_pin);
}
