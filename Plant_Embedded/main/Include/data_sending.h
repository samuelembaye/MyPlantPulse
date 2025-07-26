#ifndef DATA_SENDING_H
#define DATA_SENDING_H

#include <stdbool.h>
#include "plant_system.h"

// Initialize the data sender
void data_sender_init(void);

// Configure ThingsBoard connection parameters
void data_sender_configure(const char* url, const char* token);

// Send single telemetry value
bool send_telemetry(float temperature);

// Send multiple telemetry values in one payload
bool send_multiple_telemetry(float temp, float humidity, int battery);

// Clean up resources
void data_sender_cleanup(void);

bool data_send_plant_system(plant_system_t *system);

#endif // DATA_SENDING_H