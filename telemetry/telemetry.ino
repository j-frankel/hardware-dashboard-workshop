/*
telemetry.ino: Arduino sketch connecting potentiometer and temp sensor to Arduino, and printing json to serial

Jacob Frankel & Sally Golding
ACM x WECE 2026 Arduino Dashboard Workshop 
*/

const int POT_PIN = A0;
const int TEMP_PIN = A5;

// prevents analog data from one sensor to bleed into the other
int readStableAnalog(int pin) {
  analogRead(pin);
  delayMicroseconds(200);
  return analogRead(pin);
}

void setup() {
    Serial.begin(115200);
}

void loop() {

    // read analog pins
    int pot_raw = readStableAnalog(POT_PIN);
    int temp_raw = readStableAnalog(TEMP_PIN);

    // normalize
    float pot = pot_raw / 1023.0;
    float temp = temp_raw / 1023.0;

    unsigned long t = millis(); // capture time

    // smoke test to see if Arduino prints values to console
    // Serial.print("POT:");
    // Serial.print(pot);

    // Serial.print(" TEMP:");
    // Serial.println(temp);

    // print json data to serial
    Serial.print("{\"t_ms\":");
    Serial.print(t);

    Serial.print(",\"pot\":");
    Serial.print(pot, 4);

    Serial.print(",\"temp\":");
    Serial.print(temp, 4);

    Serial.println("}");

    delay(50);
}