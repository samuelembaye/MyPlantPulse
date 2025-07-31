#ifndef WIFI_COMMUNICATION_H
#define WIFI_COMMUNICATION_H

#include "esp_wifi.h"
#include "esp_event.h"
#include "esp_netif.h"


// Configuration - MUST MODIFY THESE!
#define TARGET_SSID  "Sam"  // Your network name
// #define TARGET_SSID  "plant"  // Your network name
#define TARGET_PASS  "123456qwert" // Your password

// Function declarations
const char* auth_mode_str(wifi_auth_mode_t auth);
void scan_networks();
void wifi_event_handler(void* arg, esp_event_base_t event_base, 
                      int32_t event_id, void* event_data);
void connect_to_network();
void wifi_init();
bool wifi_is_connected(void);
bool wait_for_network();

#endif // WIFI_COMMUNICATION_H