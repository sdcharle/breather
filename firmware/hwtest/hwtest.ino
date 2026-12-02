/*
 * Breather hardware test (ATtiny861). No battery check, no easing, no timing
 * maths: just proves the chip runs and each output works.
 *
 *   Pin 20 (PA0) : heartbeat, toggles every 0.5 s. Measure pin 20 to GND with a
 *                  multimeter: it should flip between ~0 V and ~VCC. If it does,
 *                  the chip is running, whatever the strip and motor are doing.
 *   Pin 8  (PB5) : motor, 150 ms buzz every second.
 *   Pin 14 (PA4) : strip, all LEDs step red -> green -> blue -> white -> off, 1 s each.
 *
 * SLOW_MODE 1: motor pin and heartbeat held 3 s on / 3 s off instead, so a
 * multimeter has time to settle (expect ~5 V on pin 8, ~0.7 V on Q1's base).
 */
#define SLOW_MODE  1
#include <tinyNeoPixel.h>   // not Adafruit_NeoPixel: see breather.ino

#define NUM_LEDS   5
#define LED_PIN    PIN_PA4
#define MOTOR_PIN  PIN_PB5
#define BEAT_PIN   PIN_PA0

tinyNeoPixel strip(NUM_LEDS, LED_PIN, NEO_GRB + NEO_KHZ800);

static const uint8_t colors[][3] = {
  {60, 0, 0}, {0, 60, 0}, {0, 0, 60}, {40, 40, 40}, {0, 0, 0},
};

void setup() {
  pinMode(MOTOR_PIN, OUTPUT);
  digitalWrite(MOTOR_PIN, LOW);
  pinMode(BEAT_PIN, OUTPUT);
  strip.begin();
  strip.show();
}

void loop() {
  static uint8_t step = 0;
#if SLOW_MODE
  for (uint8_t i = 0; i < NUM_LEDS; i++) strip.setPixelColor(i, 0, 0, 60);   // all blue
  strip.show();
  digitalWrite(BEAT_PIN, HIGH);
  digitalWrite(MOTOR_PIN, HIGH);
  delay(3000);
  strip.clear();
  strip.show();
  digitalWrite(BEAT_PIN, LOW);
  digitalWrite(MOTOR_PIN, LOW);
  delay(3000);
  return;
#endif
  const uint8_t *c = colors[step];
  for (uint8_t i = 0; i < NUM_LEDS; i++) strip.setPixelColor(i, c[0], c[1], c[2]);
  strip.show();

  digitalWrite(BEAT_PIN, HIGH);
  digitalWrite(MOTOR_PIN, HIGH);
  delay(150);
  digitalWrite(MOTOR_PIN, LOW);
  delay(350);
  digitalWrite(BEAT_PIN, LOW);
  delay(500);

  step = (step + 1) % (sizeof(colors) / sizeof(colors[0]));
}
