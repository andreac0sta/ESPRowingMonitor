#pragma once

#include "../peripherals/bluetooth/ble.enums.h"
#include "../utils/enums.h"

// NOLINTBEGIN(cppcoreguidelines-macro-usage, cppcoreguidelines-macro-to-enum)

// General settings
#define BAUD_RATE BaudRates::Baud115200
#define BLE_SIGNAL_STRENGTH BleSignalStrength::MaxPower
#define SUPPORT_SD_CARD_LOGGING false

// LED settings
#define LED_BLINK_FREQUENCY 1'000
#define LED_PIN GPIO_NUM_8 // Built-in LED on ESP32-C3 SuperMini
#define IS_RGB false

// Hardware settings
#define SENSOR_PIN_NUMBER GPIO_NUM_3
#define SENSOR_ON_SWITCH_PIN_NUMBER GPIO_NUM_NC
#define WAKEUP_SENSOR_PIN_NUMBER GPIO_NUM_NC
#define SD_CARD_CHIP_SELECT_PIN GPIO_NUM_NC

// Device power management settings
#define BATTERY_PIN_NUMBER GPIO_NUM_NC
#define VOLTAGE_DIVIDER_RATIO 2
#define BATTERY_VOLTAGE_MIN 3.3
#define BATTERY_VOLTAGE_MAX 4.00
#define BATTERY_LEVEL_ARRAY_LENGTH 5
#define INITIAL_BATTERY_LEVEL_MEASUREMENT_COUNT 10
#define BATTERY_MEASUREMENT_FREQUENCY 10
#define DEEP_SLEEP_TIMEOUT 2

// NOLINTEND(cppcoreguidelines-macro-usage, cppcoreguidelines-macro-to-enum)
