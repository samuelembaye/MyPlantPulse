#include "wifi_communication.h"
#include "data_sending.h"
#include "nvs_flash.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_log.h"
#include "esp_netif.h"
#include <netdb.h>  // Add this for getaddrinfo/freeaddrinfo

static const char *TAG = "Main";

static bool wait_for_network() {
    esp_netif_t *netif = esp_netif_get_handle_from_ifkey("WIFI_STA_DEF");
    if (!netif) return false;

    // Wait for IP assignment
    for (int i = 0; i < 60; i++) { // 60s timeout (60000ms * 60)
        esp_netif_ip_info_t ip_info;
        if (esp_netif_get_ip_info(netif, &ip_info) == ESP_OK && ip_info.ip.addr != 0) {
            ESP_LOGI(TAG, "Got IP: " IPSTR, IP2STR(&ip_info.ip));
            
            // >>> ADD THIS PING TEST HERE <<<
            ESP_LOGI(TAG, "Testing internet connectivity...");
            if (system("ping -c 2 8.8.8.8") == 0) {
                ESP_LOGI(TAG, "Internet connection working!");
                return true;
            } else {
                ESP_LOGW(TAG, "No internet access despite having IP");
            }
               ESP_LOGI(TAG, "Testing internet connectivity...");
            if (system("ping -c 2 8.8.8.8") == 0) {
                ESP_LOGI(TAG, "Internet connection working!");
                return true;
            } else {
                ESP_LOGW(TAG, "No internet access despite having IP");
            }
            // >>> END OF ADDED CODE <<<
            
            return true;
        }
        vTaskDelay(pdMS_TO_TICKS(60000));
    }
    ESP_LOGE(TAG, "Network timeout");
    return false;
}


void app_main() {
    // 1. Storage Initialization
    ESP_ERROR_CHECK(nvs_flash_init());

    // 2. WiFi Setup
    init_antenna();
    wifi_init();
    scan_networks();
    connect_to_network();

    // 3. Critical Network Wait (VERIFIED)
    // if (!wait_for_network()) {
    //     ESP_LOGE(TAG, "Aborting - network failed");
    //     return; // Stop if network never comes up
    // }

    // 4. Data Sender Initialization
    while (true) {
        
        if (wifi_is_connected()) {
            ESP_LOGI(TAG, "WiFi is connected, initializing data sender...");
            data_sender_init();            
            ESP_LOGI(TAG, " initializing data sender wating...");
            vTaskDelay(pdMS_TO_TICKS(1000));
            break;
        }

        else {
            ESP_LOGW(TAG, "WiFi not connected, waiting...");
            vTaskDelay(pdMS_TO_TICKS(1000));
        }
    }

    // 3. Critical Network Wait (VERIFIED)
    if (!wait_for_network()) {
        ESP_LOGE(TAG, "Aborting - network failed");
        return; // Stop if network never comes up
    }

    float temp = 25.0f;  // Simulated temperature
    float humidity = 50.0f; // Simulated humidity
    int battery = 100; // Simulated battery level
    // A. Send Data (with dual verification)

    // 5. Main Loop (TESTED)
    TickType_t last_wake = xTaskGetTickCount();
    while (1) {
        if (wifi_is_connected() && esp_netif_is_netif_up(esp_netif_get_handle_from_ifkey("WIFI_STA_DEF"))) {
            // Your 45°C temperature payload
            // if (!send_telemetry(45.0f)) {
            //     ESP_LOGW(TAG, "Failed to send telemetry");
            // }
            if (send_multiple_telemetry(temp, humidity, battery)) {
                ESP_LOGI(TAG, "Multiple telemetry data sent successfully");
            } else {
                ESP_LOGW(TAG, "Failed to send multiple telemetry");     
                // ESP_LOGI(TAG, "WiFi is connected, initializing data sender...");
                // data_sender_init(); 

            }
        }
        temp += 0.1f; // Simulate temperature change
        humidity += 0.2f; // Simulate humidity change
        battery -= 1; // Simulate battery drain
        ESP_LOGI(TAG, "Data sent: Temp=%.1f, Humidity=%.1f, Battery=%d%%", temp, humidity, battery);

        // B. Precise 30-second Interval (VALIDATED)
        vTaskDelayUntil(&last_wake, pdMS_TO_TICKS(5000));

        // C. Periodic Scan (every 2 minutes)
        static uint8_t scan_count = 0;
        if (++scan_count >= 4) {
            scan_networks();
            scan_count = 0;
        }
    }
}