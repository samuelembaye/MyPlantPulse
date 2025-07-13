idf_component_register(
    SRCS 
        "src/analog_driver.c"
        "src/spi_driver.c"
        "src/I2C_driver.c"
        "src/sensor_init.c"
        "src/sensor_reader.c"
        # "src/wifi_communication.c"
        "main.c"
    INCLUDE_DIRS 
        "include"
    REQUIRES 
        driver         # This replaces both spi_master and i2cdev
        freertos
        esp_adc 
                 
        # esp_http_client 
        # esp_wifi 
        # mbedtls
        # esp_https_ota
        # json
)