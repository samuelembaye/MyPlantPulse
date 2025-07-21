#ifndef WIFI_COMMUNICATION_H
#define WIFI_COMMUNICATION_H

#include "esp_wifi.h"
#include "esp_event.h"
#include "esp_netif.h"


// Configuration - MUST MODIFY THESE!
// #define ANTENNA_GPIO 16       // Verify with your board schematic
// #define USE_EXT_ANT  1        // 1=External, 0=Onboard
// #define TARGET_SSID  "Sam"  // Your network name
#define TARGET_SSID  "plant"  // Your network name
#define TARGET_PASS  "123456qwert" // Your password

// Function declarations
const char* auth_mode_str(wifi_auth_mode_t auth);
void init_antenna();
void scan_networks();
void wifi_event_handler(void* arg, esp_event_base_t event_base, 
                      int32_t event_id, void* event_data);
void connect_to_network();
void wifi_init();
bool wifi_is_connected(void);

#endif // WIFI_COMMUNICATION_H