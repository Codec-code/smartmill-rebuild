#include "features.hpp"

#ifdef ARDUINO
#include <Arduino.h>

void setup() {
    Serial.begin(115200);
    delay(1000);
    Serial.println("SmartMill Edge Node Booting...");
    
    // Quick test of the features
    int16_t dummy_data[] = {10, -10, 10, -10};
    double rms = calculate_rms(dummy_data, 4);
    Serial.print("Dummy RMS: ");
    Serial.println(rms);
}

void loop() {
    // Acquisition loop placeholder
    delay(1000);
}
#else
// When compiling for native tests, main() is provided by Unity.
// This block prevents the compiler from complaining about missing Arduino code.
#endif