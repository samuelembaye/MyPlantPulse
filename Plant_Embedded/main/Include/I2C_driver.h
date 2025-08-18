#ifndef I2C_DRIVER_H
#define I2C_DRIVER_H

#include "driver/i2c.h"
#include "esp_err.h"

// I2C Commands
 /**
  * @brief  temp and hum add for htu sensor 
  * 
  */
#define I2C_TEMP_CMD    0xE3
#define I2C_HUMID_CMD   0xE5

// I2C Configuration
/**
 * @brief 
 * 
 */
#define I2C_SDA_GPIO     21
#define I2C_SCL_GPIO     22
#define I2C_DEFAULT_ADDR 0x40
#define I2C_CLK_SPEED    100000 // 100 kHz

/**
 * @brief Simplified I2C initialization
 */
esp_err_t i2c_master_simple_init(i2c_port_t port, gpio_num_t sda_pin, gpio_num_t scl_pin,
                                 uint32_t clk_speed_hz, bool pullup_en);

/**
 * @brief Write data to an I2C device
 * @param port The I2C port to use
 * @param addr The I2C address of the device
 * @param data The data to write
 * @param len The length of the data
 * @return esp_err_t 
 */
esp_err_t i2c_write(i2c_port_t port, uint8_t addr, const uint8_t *data, size_t len);

/**
 * @brief Read data from an I2C device
 * @param port The I2C port to use
 * @param addr The I2C address of the device
 * @param buffer The buffer to store the read data
 * @param len The length of the data to read
 * @return esp_err_t 
 */
esp_err_t i2c_read(i2c_port_t port, uint8_t addr, uint8_t *buffer, size_t len);

/**
 * @brief Write a command and then read back a response after optional delay
 * @param port The I2C port to use
 * @param addr The I2C address of the device
 * @param command The command to send
 * @param result_buf The buffer to store the read data
 * @param result_len The length of the data to read
 * @param delay_ms 
 * @return esp_err_t 
 */
esp_err_t i2c_request_and_read(i2c_port_t port, uint8_t addr, uint8_t command,
                               uint8_t *result_buf, size_t result_len, uint32_t delay_ms);

#endif // I2C_DRIVER_H