#include "wifi_communication.h"
#include <string.h>
#include "esp_log.h"
#include "esp_netif.h"
#include "nvs_flash.h"
#include "driver/gpio.h"

static const char *TAG = "WiFiScanner";

const char* auth_mode_str(wifi_auth_mode_t auth) {
    switch(auth) {
        case WIFI_AUTH_OPEN: return "Open";
        case WIFI_AUTH_WEP: return "WEP";
        case WIFI_AUTH_WPA_PSK: return "WPA";
        case WIFI_AUTH_WPA2_PSK: return "WPA2";
        case WIFI_AUTH_WPA_WPA2_PSK: return "WPA/WPA2";
        default: return "Unknown";
    }
}

void init_antenna() {
    #if defined(ANTENNA_GPIO)
    gpio_reset_pin(ANTENNA_GPIO);
    gpio_set_direction(ANTENNA_GPIO, GPIO_MODE_OUTPUT);
    gpio_set_level(ANTENNA_GPIO, USE_EXT_ANT);
    ESP_LOGI(TAG, "Antenna: %s", USE_EXT_ANT ? "External" : "Onboard");
    #else
    ESP_LOGW(TAG, "No antenna GPIO defined");
    #endif
}

void scan_networks() {
    wifi_scan_config_t scan_conf = {
        .ssid = NULL,
        .bssid = NULL,
        .channel = 0,
        .scan_time = {
            .active = { .min = 120, .max = 300 },
            .passive = 300
        },
        .show_hidden = true
    };

    ESP_LOGI(TAG, "Scanning...");
    ESP_ERROR_CHECK(esp_wifi_scan_start(&scan_conf, true));

    uint16_t ap_count = 10;
    wifi_ap_record_t ap_info[10];
    ESP_ERROR_CHECK(esp_wifi_scan_get_ap_records(&ap_count, ap_info));

    ESP_LOGI(TAG, "Found %d networks:", ap_count);
    for (int i = 0; i < ap_count; i++) {
        ESP_LOGI(TAG, "%02d. %-32s RSSI: %3d dBm | Channel: %2d | Auth: %s",
               i+1, ap_info[i].ssid, ap_info[i].rssi,
               ap_info[i].primary, auth_mode_str(ap_info[i].authmode));
    }
}

void wifi_event_handler(void* arg, esp_event_base_t event_base, 
                      int32_t event_id, void* event_data) {
    if (event_base == WIFI_EVENT) {
        if (event_id == WIFI_EVENT_STA_CONNECTED) {
            ESP_LOGI(TAG, "Connected to %s", TARGET_SSID);
        } else if (event_id == WIFI_EVENT_STA_DISCONNECTED) {
            wifi_event_sta_disconnected_t* disc = (wifi_event_sta_disconnected_t*) event_data;
            ESP_LOGW(TAG, "Disconnected (Reason: %d), reconnecting...", disc->reason);
            esp_wifi_connect();
        }
    } else if (event_base == IP_EVENT && event_id == IP_EVENT_STA_GOT_IP) {
        ip_event_got_ip_t* event = (ip_event_got_ip_t*) event_data;
        ESP_LOGI(TAG, "Got IP: " IPSTR, IP2STR(&event->ip_info.ip));
    }
}

void connect_to_network() {
    wifi_config_t wifi_config = {
        .sta = {
            .ssid = TARGET_SSID,
            .password = TARGET_PASS,
            .threshold = {
                .authmode = WIFI_AUTH_WPA2_PSK
            }
        }
    };

    ESP_ERROR_CHECK(esp_wifi_set_config(ESP_IF_WIFI_STA, &wifi_config));
    ESP_ERROR_CHECK(esp_event_handler_instance_register(WIFI_EVENT, ESP_EVENT_ANY_ID, 
                                                     &wifi_event_handler, NULL, NULL));
    ESP_ERROR_CHECK(esp_event_handler_instance_register(IP_EVENT, IP_EVENT_STA_GOT_IP, 
                                                     &wifi_event_handler, NULL, NULL));
    ESP_LOGI(TAG, "Connecting to %s...", TARGET_SSID);
    ESP_ERROR_CHECK(esp_wifi_connect());
}

void wifi_init() {
    ESP_ERROR_CHECK(esp_netif_init());
    ESP_ERROR_CHECK(esp_event_loop_create_default());
    esp_netif_create_default_wifi_sta();
    
    wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(esp_wifi_init(&cfg));
    ESP_ERROR_CHECK(esp_wifi_set_mode(WIFI_MODE_STA));
    ESP_ERROR_CHECK(esp_wifi_start());
}


bool wifi_is_connected(void) {
    wifi_ap_record_t ap_info;
    return (esp_wifi_sta_get_ap_info(&ap_info) == ESP_OK);
}