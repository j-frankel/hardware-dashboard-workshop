/*
telemetry.ino: Arduino sketch connecting potentiometer and temp sensor to Arduino, and printing json to serial

Jacob Frankel & Sally Golding
ACM x WECE 2026 Arduino Dashboard Workshop 
*/

// TODO: set pins for potentiometer and temp sensor

// prevents analog data from one sensor to bleed into the other
int readStableAnalog(int pin) {
  analogRead(pin);
  delayMicroseconds(200);
  return analogRead(pin);
}

void setup() {
    // TODO: setup serial and baud rate
}

void loop() {

    // TODO: read analog pins

    // TODO: normalize pin vals

    // TODO: capture time for chart

    // TODO: write test to print arduino port vals to console


    // Serial.print("{\"t_ms\":");
    // Serial.print(t);

    // Serial.print(",\"pot\":");
    // Serial.print(pot, 4);

    // Serial.print(",\"temp\":");
    // Serial.print(temp, 4);

    // Serial.println("}");

    delay(50);
}