/*
 * Breather — a paced-breathing light + haptic guide for the ATtiny85 / ATtiny861.
 *
 *   Inhale : the NeoPixel strip fills left -> right over INHALE_MS.
 *   Buzz   : the vibration motor gives a short pulse.
 *   Exhale : the strip empties right -> left over EXHALE_MS.
 *   Buzz   : short pulse, and the cycle repeats.
 *
 * Board : ATtiny85 or ATtiny861(A) @ 8 MHz internal (ATTinyCore, "No bootloader").
 *         The chip is detected at compile time; just pick the right board in Tools.
 * Lib   : Adafruit NeoPixel (ATtiny85) / tinyNeoPixel, bundled with ATTinyCore (ATtiny861)
 *
 * Wiring, ATtiny85 (docs/wiring.svg):
 *   PB1 (pin 6) --[330R]--> strip DIN
 *   PB0 (pin 5) --[1k]----> NPN base, motor on the collector side
 *
 * Wiring, ATtiny861 (docs/wiring-861.svg):
 *   PA4 (pin 14) --[330R]--> strip DIN
 *   PB5 (pin 8)  --[1k]----> NPN base, motor on the collector side
 *   AVCC (pin 15) to VCC and AGND (pin 16) to GND: both are required.
 */

// ============================ CONFIG ============================
#define NUM_LEDS       5        // LEDs on the strip (RAM: 3 bytes each, keep <= ~100)
#if defined(__AVR_ATtiny861__) || defined(__AVR_ATtiny461__) || defined(__AVR_ATtiny261__)
  #define CHIP_X61
  #if !defined(PIN_PA4) || !defined(PIN_PB5)
    #error "PIN_PA4/PIN_PB5 not defined: update ATTinyCore to 1.4 or newer"
  #endif
  #define LED_PIN      PIN_PA4  // physical pin 14
  #define MOTOR_PIN    PIN_PB5  // physical pin 8 (OC1D, PWM capable)
#elif defined(__AVR_ATtiny85__) || defined(__AVR_ATtiny45__) || defined(__AVR_ATtiny25__)
  #define LED_PIN      1        // PB1, physical pin 6
  #define MOTOR_PIN    0        // PB0, physical pin 5 (PWM capable)
#else
  #error "Unsupported chip: select ATtiny85 or ATtiny861 in Tools > Chip"
#endif

#define INHALE_MS      5500UL   // fill time
#define EXHALE_MS      5500UL   // empty time

#define COLOR_R        0        // breath colour (0-255 each)
#define COLOR_G        60
#define COLOR_B        255
#define BRIGHTNESS     80       // global brightness 0-255 (big effect on battery life)

#define BUZZ_MS        120      // length of each vibration pulse
#define MOTOR_POWER    255      // PWM duty 0-255; lower it if a 3 V motor is too harsh at 4.5 V+

#define EASING         0        // 0 = linear fill, 1 = smoothstep (slow at the ends, like real breath)
#define FRAME_MS       16       // ~60 fps; raise for very long strips

#define LOW_BATT_CHECK 1        // 1 = switch to LOW_BATT colour when the supply sags
#define LOW_BATT_MV    3400     // threshold in millivolts
#define LOW_R          255      // low-battery colour (amber)
#define LOW_G          70
#define LOW_B          0
// ================================================================

// The ATtiny861 needs ATTinyCore's tinyNeoPixel: at 8 MHz, Adafruit_NeoPixel
// only drives ports B/C/D/F, and on the 861 it silently writes PORTB instead of
// PORTA, so data for PA4 comes out on PB4. tinyNeoPixel sends on the port set
// in Tools > "tinyNeoPixel port", which must be "Port A" for PA4 (the default).
#ifdef CHIP_X61
  #include <tinyNeoPixel.h>
  typedef tinyNeoPixel NeoStrip;
#else
  #include <Adafruit_NeoPixel.h>
  typedef Adafruit_NeoPixel NeoStrip;
#endif

NeoStrip strip(NUM_LEDS, LED_PIN, NEO_GRB + NEO_KHZ800);

enum Phase : uint8_t { INHALE, EXHALE };

static Phase    phase = INHALE;
static uint32_t phaseStart;
static uint32_t buzzStart;
static bool     buzzing = false;
static uint8_t  cr = COLOR_R, cg = COLOR_G, cb = COLOR_B;

// ---------------------------------------------------------------- motor
static void motorOn() {
#if MOTOR_POWER >= 255
  digitalWrite(MOTOR_PIN, HIGH);
#else
  analogWrite(MOTOR_PIN, MOTOR_POWER);
#endif
}

static void motorOff() {
  digitalWrite(MOTOR_PIN, LOW);
}

static void buzz(uint32_t now) {
  motorOn();
  buzzing   = true;
  buzzStart = now;
}

// ---------------------------------------------------------------- battery
#if LOW_BATT_CHECK
// Measure VCC against the internal 1.1 V bandgap. Accuracy is ~±10% per chip;
// tweak the constant (1.1 * 1023 * 1000) if your reading is off.
static uint16_t readVccMv() {
  ADCSRA |= _BV(ADEN);
#ifdef CHIP_X61
  ADCSRB &= ~(_BV(MUX5) | _BV(REFS2));    // MUX5 = 0, REFS2 = 0
  ADMUX = _BV(MUX4) | _BV(MUX3) | _BV(MUX2) | _BV(MUX1);  // Vref = VCC, input = VBG (011110)
#else
  ADMUX = _BV(MUX3) | _BV(MUX2);          // Vref = VCC, input = 1.1 V bandgap
#endif
  delay(2);                               // let the bandgap settle
  ADCSRA |= _BV(ADSC);
  while (bit_is_set(ADCSRA, ADSC)) {}
  uint16_t raw = ADC;
  if (raw == 0) return 0xFFFF;
  return (uint16_t)(1125300UL / raw);
}

static void checkBattery() {
  // Measured right after the strip is dark, so the LEDs aren't dragging VCC down.
  if (readVccMv() < LOW_BATT_MV) {        // latch: once low, stay low
    cr = LOW_R; cg = LOW_G; cb = LOW_B;
  }
}
#endif

// ---------------------------------------------------------------- render
// p in 0..1024  ->  eased 0..1024
static uint16_t ease(uint16_t p) {
#if EASING
  uint32_t q = p;
  return (uint16_t)((q * q * (3072UL - 2 * q)) >> 20);   // 3p^2 - 2p^3
#else
  return p;
#endif
}

// level in "sub-pixels": 0 .. NUM_LEDS*256. The leading LED fades in smoothly.
static void render(uint32_t level) {
  uint16_t full = level >> 8;
  uint8_t  frac = level & 0xFF;

  for (uint16_t i = 0; i < NUM_LEDS; i++) {
    if (i < full) {
      strip.setPixelColor(i, cr, cg, cb);
    } else if (i == full && frac) {
      uint16_t f = ((uint16_t)frac * frac) >> 8;          // rough gamma so the fade looks even
      strip.setPixelColor(i, (cr * f) >> 8, (cg * f) >> 8, (cb * f) >> 8);
    } else {
      strip.setPixelColor(i, 0);
    }
  }
  strip.show();
}

// ---------------------------------------------------------------- main
void setup() {
  pinMode(MOTOR_PIN, OUTPUT);
  motorOff();

  // unused pins -> pull-ups so they don't float and waste current
  for (uint8_t pin = 0; pin < NUM_DIGITAL_PINS; pin++) {
    if (pin != LED_PIN && pin != MOTOR_PIN) pinMode(pin, INPUT_PULLUP);
  }

  strip.begin();
  strip.setBrightness(BRIGHTNESS);
  strip.clear();
  strip.show();

#if LOW_BATT_CHECK
  checkBattery();
#endif

  phaseStart = millis();
  buzz(phaseStart);                       // "begin inhaling"
}

void loop() {
  uint32_t now = millis();

  if (buzzing && (now - buzzStart) >= BUZZ_MS) {
    motorOff();
    buzzing = false;
  }

  uint32_t dur = (phase == INHALE) ? INHALE_MS : EXHALE_MS;
  uint32_t t   = now - phaseStart;

  if (t >= dur) {
    phaseStart += dur;                    // keep a drift-free cadence
    phase = (phase == INHALE) ? EXHALE : INHALE;
    buzz(now);
#if LOW_BATT_CHECK
    if (phase == INHALE) checkBattery();
#endif
    dur = (phase == INHALE) ? INHALE_MS : EXHALE_MS;
    t   = now - phaseStart;
    if (t > dur) t = dur;
  }

  uint16_t p = (uint16_t)((t * 1024UL) / dur);
  uint16_t e = ease(p > 1024 ? 1024 : p);
  if (phase == EXHALE) e = 1024 - e;

  render(((uint32_t)e * NUM_LEDS * 256UL) >> 10);
  delay(FRAME_MS);
}
