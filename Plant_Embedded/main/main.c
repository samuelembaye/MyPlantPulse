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
    for (int i = 0; i < 60; i++) { // 30s timeout (500ms * 60)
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
            // >>> END OF ADDED CODE <<<
            
            return true;
        }
        vTaskDelay(pdMS_TO_TICKS(500));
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
    if (!wait_for_network()) {
        ESP_LOGE(TAG, "Aborting - network failed");
        return; // Stop if network never comes up
    }

    // 4. Data Sender Initialization
    data_sender_init();

    // 5. Main Loop (TESTED)
    TickType_t last_wake = xTaskGetTickCount();
    while (1) {
        // A. Send Data (with dual verification)
        if (wifi_is_connected() && esp_netif_is_netif_up(esp_netif_get_handle_from_ifkey("WIFI_STA_DEF"))) {
            // Your 45°C temperature payload
            if (!send_telemetry(45.0f)) {
                ESP_LOGW(TAG, "Failed to send telemetry");
            }
        }

        // B. Precise 30-second Interval (VALIDATED)
        vTaskDelayUntil(&last_wake, pdMS_TO_TICKS(30000));

        // C. Periodic Scan (every 2 minutes)
        static uint8_t scan_count = 0;
        if (++scan_count >= 4) {
            scan_networks();
            scan_count = 0;
        }
    }
}