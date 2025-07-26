idf_component_register(
    SRCS 
        "main.c"
        "src/analog_driver.c"
        "src/spi_driver.c"
        "src/I2C_driver.c"
        "src/sensor_init.c"
        # "src/sensor_reader.c"
        "src/wifi_communication.c"
        "src/data_sending.c"
        "src/plant_system.c"
        # "src/init_all.c"

       
    INCLUDE_DIRS 
        "include"
    REQUIRES 
        driver         # This replaces both spi_master and i2cdev
        freertos
        esp_adc 
        esp_netif 
        esp_event 
        lwip 
        esp_http_client 
        esp_wifi 
        mbedtls
        nvs_flash
        json
)