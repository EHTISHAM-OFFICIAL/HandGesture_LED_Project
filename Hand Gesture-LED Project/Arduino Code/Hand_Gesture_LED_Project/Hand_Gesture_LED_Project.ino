// ----------------------
// Hand Gesture LED Control with Reset Button
// ----------------------

// Define pins for 5 LEDs
const int ledPins[5] = {2, 3, 4, 5, 6}; // Thumb -> Pinky

// Define pin for reset button
const int resetButtonPin = 7;

void setup() {
  // Initialize serial communication
  Serial.begin(9600);

  // --- Ensure all LEDs are OFF at start ---
  for (int i = 0; i < 5; i++) {
    pinMode(ledPins[i], OUTPUT);
    digitalWrite(ledPins[i], LOW); // Turn off
  }

  // Set reset button pin as INPUT_PULLUP
  pinMode(resetButtonPin, INPUT_PULLUP);

  // Optional: give a short delay for initialization
  delay(100);
}

void loop() {
  // --- Check reset button ---
  if (digitalRead(resetButtonPin) == LOW) { // Button pressed
    for (int i = 0; i < 5; i++) {
      digitalWrite(ledPins[i], LOW); // Turn off all LEDs
    }
    // Small delay to debounce button
    delay(200);
  }

  // --- Check serial input ---
  if (Serial.available() >= 5) {
    byte fingerStates[5];

    // Read 5 bytes
    for (int i = 0; i < 5; i++) {
      fingerStates[i] = Serial.read();
    }

    // Update LEDs
    for (int i = 0; i < 5; i++) {
      if (fingerStates[i] == 1) {
        digitalWrite(ledPins[i], HIGH);
      } else {
        digitalWrite(ledPins[i], LOW);
      }
    }
  }
}
