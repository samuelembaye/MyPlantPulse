#ifndef WIFI_COMMUNICATION_H
#define WIFI_COMMUNICATION_H

#include "esp_wifi.h"
#include "esp_http_client.h"
#include "esp_log.h"


#include "esp_crt_bundle.h"  // Guaranteed available in v5.4.2
#include "cJSON.h"
// Sensor data structure
typedef struct {
    float temp1;
    float hum1;
    float temp2;
    float hum2;
    float soil_moist1;
    float soil_moist2;
    float soil_moist3;
} sensor_data_t;

/**
 * @brief Initialize Wi-Fi in STA mode and connect to network
 * @param ssid Wi-Fi network name
 * @param password Wi-Fi password
 */
void wifi_init_sta(const char* ssid, const char* password);

/**
 * @brief Send sensor data to server via HTTPS POST
 * @param data Pointer to sensor data structure
 * @param url HTTPS endpoint URL
 */
void https_post_sensor_data(const sensor_data_t* data, const char* url);

#endif // WIFI_COMMUNICATION_H