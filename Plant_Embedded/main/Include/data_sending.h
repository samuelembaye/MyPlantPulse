#ifndef DATA_SENDING_H
#define DATA_SENDING_H

#include <stdbool.h>
#include "plant_system.h"

// Initialize the data sender
void data_sender_init(void);

// Configure ThingsBoard connection parameters
/**
 * @brief Configure the ThingsBoard connection parameters.
 *
 * @param url The ThingsBoard server URL.
 * @param token The access token for the device.
 */
void data_sender_configure(const char* url, const char* token);

// Send single telemetry value
/**
 * @brief Send a single telemetry value to ThingsBoard.
 *
 * @param temperature The temperature value to send.
 * @return true if the data was sent successfully, false otherwise.
 */
bool send_telemetry(float temperature);

// Send multiple telemetry values in one payload
bool send_multiple_telemetry(float temp, float humidity, int battery);

// Clean up resources
/**
 * @brief   Clean up the data sender resources.
 * This function should be called when the application is done using the data sender
 * 
 * 
 */
void data_sender_cleanup(void);

/**
 * @brief Send the plant system data to ThingsBoard.
 *
 * @param system The plant system data to send.
 * @return true if the data was sent successfully, false otherwise.
 */
bool data_send_plant_system(plant_system_t *system);

#endif // DATA_SENDING_H