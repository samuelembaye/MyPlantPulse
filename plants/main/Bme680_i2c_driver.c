#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include "esp_log.h"
#include "esp_err.h"
#include <math.h>
#include "hal/i2c_types.h"
#include "driver/i2c_master.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include <stdbool.h>
#include <driver/i2c.h>


#define I2_SDA_GPIO GPIO_NUM_4
#define I2_SCL_GPIO GPIO_NUM_5
#define I2C_MASTER_FREQ_HZ         100000          // Frequency of the I2C bus
#define BME680_ADDRESS       0x77          
// #define READ_BIT   I2C_MASTER_READ  /*!< I2C master read */
// #define WRITE_BIT  I2C_MASTER_WRITE
// #define ACK_CHECK_EN true


static const char *TAG = "BME680";
i2c_master_dev_handle_t dev_handle;
i2c_master_bus_handle_t bus_handle;

int init_sensor(){

    i2c_master_bus_config_t i2c_mst_config = {
    .clk_source = I2C_CLK_SRC_DEFAULT,
    .i2c_port = I2C_NUM_0,
    .sda_io_num = I2_SDA_GPIO,
    .scl_io_num = I2_SCL_GPIO,
    .glitch_ignore_cnt = 7,
    .flags.enable_internal_pullup = true,
    };

 // ESP_ERROR_CHECK(i2c_new_master_bus(&i2c_mst_config, &bus_handle));
    esp_err_t err = i2c_new_master_bus(&i2c_mst_config, &bus_handle);

    if (err != ESP_OK) {
        ESP_LOGE(TAG, "Failed to create I2C bus: %s", esp_err_to_name(err));
    
    }

    i2c_device_config_t dev_cfg = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7,
        .device_address = BME680_ADDRESS,
        .scl_speed_hz = I2C_MASTER_FREQ_HZ,
    };
 

    err = i2c_master_bus_add_device(bus_handle, &dev_cfg, &dev_handle);
    //ESP_ERROR_CHECK(i2c_master_bus_add_device(bus_handle, &dev_cfg, &dev_handle));
    if (err != ESP_OK) {
            ESP_LOGE(TAG, "Failed to add I2C device: %s", esp_err_to_name(err));
            i2c_del_master_bus(bus_handle);  
            return err;
        }
        
 // ESP_ERROR_CHECK(i2c_master_probe(bus_handle, LM75_ADDRESS, -1));
    for (uint8_t addr = 0x03; addr <0x78; addr++) {
        
       
   // ESP_LOGI(TAG, "Probing address 0x%02X", addr); // 打印当前探测的地址
    esp_err_t err = i2c_master_probe(bus_handle, addr, 1000 / portTICK_PERIOD_MS);
        if (err == ESP_OK) {
            ESP_LOGI(TAG, "Found device at address 0x%02X", addr);
        } 

    }

    ESP_LOGI(TAG, "Scan complete");

return 0;

}



float Raw_TemperatureData(uint32_t *raw){

    uint8_t reg_addr=0x22;
    uint8_t buff[3] = {0};
    esp_err_t err = i2c_master_transmit_receive(dev_handle, &reg_addr, 1, buff, 3, -1);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "I2C read failed: %s", esp_err_to_name(err));
        return err;
    }

    int32_t raw_temp = (buff[0] << 12) | (buff[1] << 4) | (buff[2] >> 4);
    float temperature = (float)raw_temp / 16.0f - 50.0f;
return temperature;
    
}


void app_main(void)
{

    /* Configure the peripheral according to the LED type */
    uint32_t raw_data;
  init_sensor();
 Raw_TemperatureData(&raw_data);
   printf("Temperature: %.2f°C\n",  Raw_TemperatureData(&raw_data)); 
  
}
