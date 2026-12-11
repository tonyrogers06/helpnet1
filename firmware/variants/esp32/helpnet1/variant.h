// ============================================================================
// HELPNET1 VARIANT - ESP32 Dev Kit V1 + SX1278 LoRa + OLED SSD1306
// For Disaster Relief Communication Network
// ============================================================================

#ifndef VARIANT_H
#define VARIANT_H

// ===== OLED I2C Display Configuration =====
// SSD1306 128x64 OLED display via I2C
#define I2C_SDA 21
#define I2C_SCL 22
#define HAS_SCREEN 1
#define SCREEN_I2C_ADDR 0x3C
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64

// ===== Screen Settings =====
#define SCREEN_ON_TIME 0      // 0 = Never turn off screen (always on)
// Other options:
// 10 = 10 seconds
// 30 = 30 seconds
// 60 = 1 minute
// 300 = 5 minutes
// -1 = Use default (usually 30 seconds)
#define SCREEN_TRANSITION_FRAMERATE 30  // Lower refresh for power savings
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64

// ===== LoRa Radio - SX1278 Configuration =====
// SPI pins for LoRa radio
#define LORA_MOSI 27      // GPIO 27 - SPI MOSI
#define LORA_MISO 19      // GPIO 19 - SPI MISO
#define LORA_SCK 5        // GPIO 5 - SPI Clock
#define LORA_CS 18        // GPIO 18 - Chip Select (NSS)

// LoRa Interrupt and Control pins
#define LORA_DIO0 26      // GPIO 26 - DIO0 (RXdone, TXdone interrupt)
#define LORA_DIO1 33      // GPIO 33 - DIO1 (Timeout, ValidHeader)
#define LORA_DIO2 32      // GPIO 32 - DIO2 (FhssChangeChannel)
#define LORA_RESET 23     // GPIO 23 - Reset pin

// RFM95/SX127x specific configuration
#define USE_RF95          // Enable RFM95/SX127x support
// SX1278 on this board does not use external RX/TX switch pins.

// ===== Force EU_433 Region =====

#define MESHTASTIC_REGION 2  // EU_433
// ===== Power and Battery Monitoring =====
#define BATTERY_PIN 35    // GPIO 35 - ADC for battery voltage measurement
#define ADC_CHANNEL ADC1_GPIO35_CHANNEL
#define ADC_MULTIPLIER 1.47  // Voltage divider multiplier (adjust based on your divider)
//1.85 default multiplier

// ===== User Input Button =====
#define BUTTON_PIN 0      // GPIO 0 - ESP32 boot button, kept functional
#define BUTTON_NEED_PULLUP 1
#define ALT_BUTTON_PIN 17 // GPIO 17 - external user button to GND

// ===== Optional LED Status Indicator =====
#define LED_PIN 2         // GPIO 2 - Status LED (optional, set -1 to disable)

// ===== Radio Frequency Configuration =====
// Adjust based on your region:
// Americas (North/South America): 915 MHz
// Europe: 868 MHz
// Asia Pacific: 433 MHz or 920-925 MHz depending on country
#define HW_VERSION_COUNTRY_CODE 'EU'  // India (433 MHz)
#define RF95_FREQ 433.0   // Change to match your region

// ===== Device Identification =====
#define HW_VENDOR "Helpnet1"
#define HW_VERSION "1.0"
#define DEVICE_NAME "Helpnet1"

// ===== Disable Unnecessary Features for Disaster Response =====
// Reduce power consumption and simplify for emergency use
#define NO_GPS 1          // Disable GPS (static location device)
//#define MESHTASTIC_EXCLUDE_MQTT 1  // Disable MQTT
#define MESHTASTIC_EXCLUDE_CANNBUS 1 // Disable CAN

// ===== Display Optimization =====
#define SCREEN_TRANSITION_FRAMERATE 30  // Lower refresh rate for battery savings

#define EXT_PWR_DETECT 4    // Pin to detect connected external power source for LILYGO® TTGO T-Energy T18 and other DIY boards
#define EXT_NOTIFY_OUT 12   // Overridden default pin to use for Ext Notify Module (#975).
#define MESHTASTIC_DISABLE_DEEP_SLEEP 1

#endif // VARIANT_H
