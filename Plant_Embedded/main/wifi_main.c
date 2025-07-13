#include "wifi_communication.h"

void app_main() {
    // Initialize Wi-Fi
    wifi_init_sta("YourWiFiSSID", "YourWiFiPassword");

    // Wait for connection
    vTaskDelay(pdMS_TO_TICKS(5000));

    // Example sensor data
    sensor_data_t data = {
        .temp1 = 25.5,
        .hum1 = 60.2,
        .temp2 = 24.8,
        .hum2 = 58.7,
        .soil_moist1 = 45.0,
        .soil_moist2 = 42.5,
        .soil_moist3 = 47.8
    };

    // Send data
    https_post_sensor_data(&data, "https://your-api.com/sensor-data");
}