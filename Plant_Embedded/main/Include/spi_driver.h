// #ifndef SPI_DRIVER_H
// #define SPI_DRIVER_H

// #include <string.h>
// #include "driver/spi_master.h"
// #include "driver/gpio.h"
// #include "esp_err.h"

// // BME680 Register Definitions
// #define BME680_REG_CHIP_ID       0x50
// #define BME680_REG_CTRL_HUM      0x72
// #define BME680_REG_STATUS        0x73
// #define BME680_REG_CTRL_MEAS     0x74
// #define BME680_REG_CONFIG        0x75
// #define BME680_REG_PRESS_MSB     0x1F
// #define BME680_REG_TEMP_MSB      0x22
// #define BME680_REG_HUMID_MSB     0x25
// #define BME680_REG_RESET         0x60

// // SPI Configuration
// #define PRIMARY_SPI_HOST     SPI2_HOST
// #define PRIMARY_MOSI_GPIO    4  // BME680 SDI (Serial Data In)
// #define PRIMARY_MISO_GPIO    5  // BME680 SDO (Serial Data Out)
// #define PRIMARY_SCLK_GPIO    6  // BME680 SCK (Serial Clock)
// #define PRIMARY_CS_GPIO      8  // BME680 CS (Chip Select)


// #define SPI_CLOCK_SPEED_HZ   1000000  // 1MHz
// #define SPI_MODE             0
// #define SPI_QUEUE_SIZE       7
// #define SPI_DMA_CHANNEL      SPI_DMA_CH_AUTO

// // Calibration structure
// typedef struct {
//     uint16_t par_t1;
//     int16_t par_t2;
//     int8_t par_t3;
//     uint16_t par_h1;
//     uint16_t par_h2;
//     int8_t par_h3;
// } bme680_calib_data;

// // SPI Configuration structure
// typedef struct {
//     spi_host_device_t host;
//     gpio_num_t mosi_pin;
//     gpio_num_t miso_pin;
//     gpio_num_t sclk_pin;
//     gpio_num_t cs_pin;
// } spi_config_t;

// // Core SPI Functions
// esp_err_t spi_controller_init(const spi_config_t *config, spi_device_handle_t *handle);
// esp_err_t spi_deinit(spi_host_device_t host);

// // Register Operations
// esp_err_t spi_write_register(spi_device_handle_t handle, uint8_t reg_addr, const uint8_t *data, size_t len);
// esp_err_t spi_read_registers(spi_device_handle_t handle, uint8_t reg_addr, uint8_t *buffer, size_t len);

// // BME680 Specific Functions
// bool bme680_init(spi_device_handle_t handle);
// bool bme680_read_calibration_data(spi_device_handle_t handle, bme680_calib_data *calib);
// bool bme680_read_sensor_data(spi_device_handle_t handle, float *temperature, float *humidity);

// // Debug/Test Functions
// void spi_test_gpio(gpio_num_t pin);
// void spi_print_config(const spi_config_t *config);

// #endif // SPI_DRIVER_H

#ifndef SPI_DRIVER_H
#define SPI_DRIVER_H

#include <string.h>
#include "driver/spi_master.h"
#include "driver/gpio.h"
#include "esp_err.h"

// BME680 Register Definitions
#define BME680_REG_CHIP_ID       0x50
#define BME680_REG_CTRL_HUM      0x72
#define BME680_REG_STATUS        0x73
#define BME680_REG_CTRL_MEAS     0x74
#define BME680_REG_CONFIG        0x75
#define BME680_REG_PRESS_MSB     0x1F
#define BME680_REG_TEMP_MSB      0x22
#define BME680_REG_HUMID_MSB     0x25
#define BME680_REG_RESET         0x60
#define BME680_CHIP_ID          0x61
#define PAGE_SELECT_BIT         (1 << 4) // Bit to select memory page



#define BME680_REG_CALIB_START1 0x89
#define BME680_REG_CALIB_START2 0xE1
// SPI Host Device Types

// // SPI Configuration
// #define PRIMARY_SPI_HOST     SPI2_HOST
// #define PRIMARY_MOSI_GPIO    4  // BME680 SDI (Serial Data In)
// #define PRIMARY_MISO_GPIO    5  // BME680 SDO (Serial Data Out)
// #define PRIMARY_SCLK_GPIO    6  // BME680 SCK (Serial Clock)
// #define PRIMARY_CS_GPIO      8  // BME680 CS (Chip Select)

#define PRIMARY_SPI_HOST     SPI2_HOST
#define PRIMARY_MOSI_GPIO    18
#define PRIMARY_MISO_GPIO    19
#define PRIMARY_SCLK_GPIO    20
#define PRIMARY_CS_GPIO      23  // Using GPIO23 (conflict-free)

#define SPI_CLOCK_SPEED_HZ   1000000  // 1MHz
#define SPI_MODE             0
#define SPI_QUEUE_SIZE       7
#define SPI_DMA_CHANNEL      SPI_DMA_CH_AUTO

// Calibration structure
typedef struct {
    // Temperature calibration
    uint16_t par_t1;
    int16_t par_t2;
    int8_t par_t3;
    
    // Humidity calibration
    uint16_t par_h1;
    uint16_t par_h2;
    int8_t par_h3;
    int8_t par_h4;
    int8_t par_h5;
    uint8_t par_h6;
    int8_t par_h7;
} bme680_calib_data;

typedef struct {
    float temperature;
    float pressure;
    float humidity;
    float gas_resistance;
} bme680_data_t;
// Global calibration variable
extern bme680_calib_data g_calib;
// SPI Configuration structure
typedef struct {
    spi_host_device_t host;
    gpio_num_t mosi_pin;
    gpio_num_t miso_pin;
    gpio_num_t sclk_pin;
    gpio_num_t cs_pin;
} spi_config_t;

// Core SPI Functions
esp_err_t spi_controller_init(const spi_config_t *config, spi_device_handle_t *handle);
esp_err_t spi_deinit(spi_host_device_t host);

// Register Operations
esp_err_t spi_write_register(spi_device_handle_t handle, uint8_t reg_addr, const uint8_t *data, size_t len);
esp_err_t spi_read_registers(spi_device_handle_t handle, uint8_t reg_addr, uint8_t *buffer, size_t len);

// BME680 Specific Functions
bool bme680_init(spi_device_handle_t handle);
bool bme680_read_calibration_data(spi_device_handle_t handle, bme680_calib_data *calib);
bool bme680_read_sensor_data(spi_device_handle_t handle, float *temperature, float *humidity);

// Debug/Test Functions
void spi_test_gpio(gpio_num_t pin);
void spi_print_config(const spi_config_t *config);
bool bme680_read_all_sensors(spi_device_handle_t spi, bme680_data_t *data);
void print_sensor_data(spi_device_handle_t spi) ;
float compensate_temperature(int32_t raw_temp_adc, const bme680_calib_data *calib);
float compensate_pressure(int32_t raw_pres_adc, const bme680_calib_data *calib);
float compensate_humidity(int32_t raw_hum_adc, const bme680_calib_data *calib);
float compensate_gas_resistance(uint16_t raw_gas_adc, uint8_t gas_range);
bool bme680_trigger_forced_measurement(spi_device_handle_t spi);

esp_err_t bme680_set_spi_mem_page(spi_device_handle_t handle, uint8_t page);

#endif // SPI_DRIVER_H