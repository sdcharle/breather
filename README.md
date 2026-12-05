# Breather 🫁

A tiny paced-breathing guide, inspired by *Breath* by James Nestor. A strip of NeoPixels fills slowly from left to right while you breathe in. A small motor buzzes. The strip empties while you breathe out. Another buzz, then it repeats. At 5.5 s in and 5.5 s out you get about 5.5 breaths a minute, the "resonant breathing" pace.

![wiring](docs/wiring.svg)

```
inhale ──fill──▶ 5.5 s ─ bzz ─ exhale ◀──empty── 5.5 s ─ bzz ─ (repeat)
```

## Repo layout

| Path | What |
|---|---|
| `firmware/breather/breather.ino` | Arduino sketch. Builds for the ATtiny85 **or** ATtiny861; the chip is detected from the board you pick |
| `docs/wiring.svg` | Wiring diagram, ATtiny85 |
| `docs/wiring-861.svg` | Wiring diagram, ATtiny861 |
| `docs/programming-ftdi.svg` | Wiring for programming with an FT232R USB-serial adapter |
| `docs/programming-arduino.svg` | Wiring for programming with an Arduino Uno/Nano as ISP |
| `firmware/hwtest/hwtest.ino` | Hardware test for the 861: heartbeat on pin 20, motor pulses, strip all blue. `SLOW_MODE 1` holds outputs 3 s on / 3 s off for multimeter checks |
| `firmware/flash-ftdi.sh`, `firmware/ft232r6.conf` | Script and avrdude config for flashing with that adapter |
| `case/breathing_case.scad` | 3D-printed case, editable OpenSCAD source |
| `case/breathing_case_base.stl`, `case/breathing_case_lid.stl` | Print-ready case parts |

## Parts (BOM)

| Ref | Part | Notes |
|---|---|---|
| U1 | ATtiny85-20PU (DIP-8) **or** ATtiny861A-PU (DIP-20) | Use a DIP socket so you can pull the chip to reflash it. See [ATtiny861 version](#attiny861-version) |
| LED1…n | WS2812B / NeoPixel strip, any length *n* | 60 LED/m strip, cut to length. 8 to 12 LEDs is a good handheld size |
| M1 | 3 V coin vibration motor, 10 mm | 60 to 90 mA typical |
| Q1 | 2N2222 / PN2222 NPN (or an AO3400 logic-level N-MOSFET) | The ATtiny pin can't drive the motor directly |
| D1 | 1N4148 or 1N5819 | Flyback diode across the motor. Don't skip it |
| R1 | 330 Ω | In series with the data line, mounted close to the strip's DIN |
| R2 | 1 kΩ | Base resistor for Q1 (use 100 Ω plus a 100 kΩ pull-down if you use a MOSFET) |
| C1 | 100 nF ceramic | Decoupling, right at the VCC/GND pins (85: pins 8 and 4; 861: pins 5 and 6) |
| C2 | 470 to 1000 µF, 6.3 V+ electrolytic | Across the strip's power at its input end. Watch the polarity |
| SW1 | Slide switch | In series with battery + |
| BT1 | See [Batteries](#batteries) | |

## Pinout

```
              ATtiny85
            ┌───╮╭───┐
   (RST) 1 ─┤   ╰╯   ├─ 8  VCC ──── +V
   (PB3) 2 ─┤        ├─ 7  (PB2)
   (PB4) 3 ─┤        ├─ 6  PB1 ──[330Ω]──▶ strip DIN
     GND 4 ─┤        ├─ 5  PB0 ──[1kΩ]───▶ Q1 base
            └────────┘
```

Motor side: `+V → motor → Q1 collector`, `Q1 emitter → GND`, and D1 across the motor with its **cathode (stripe) toward +V**.

### ATtiny861 version

![wiring, ATtiny861](docs/wiring-861.svg)

```
                           ATtiny861
                         ┌─────╮╭─────┐
          (MOSI) PB0  1 ─┤            ├─ 20 PA0
          (MISO) PB1  2 ─┤            ├─ 19 PA1
           (SCK) PB2  3 ─┤            ├─ 18 PA2
                 PB3  4 ─┤            ├─ 17 PA3
          +V ─── VCC  5 ─┤            ├─ 16 AGND ─── GND
         GND ─── GND  6 ─┤            ├─ 15 AVCC ─── +V
                 PB4  7 ─┤            ├─ 14 PA4 ──[330Ω]──▶ strip DIN
   Q1 ◀──[1kΩ]── PB5  8 ─┤            ├─ 13 PA5
                 PB6  9 ─┤            ├─ 12 PA6
           (RST) PB7 10 ─┤            ├─ 11 PA7
                         └────────────┘
```

| Signal | ATtiny85 | ATtiny861 |
|---|---|---|
| Strip DIN (via R1) | PB1, pin 6 | PA4, pin 14 |
| Motor (via R2 to Q1) | PB0, pin 5 | PB5, pin 8 |
| VCC / GND | pins 8 / 4 | pins 5 / 6 **and** AVCC 15 / AGND 16 |

Everything else (strip, motor driver, C2, battery) is wired exactly the same.

- **Wire AVCC (pin 15) to VCC and AGND (pin 16) to GND.** They power port A and the ADC. With them floating, the LED data pin won't work and the battery check reads garbage. A second 100 nF cap across pins 15/16 doesn't hurt.
- On the 861 neither signal shares a pin with the ISP lines (PB0, PB1, PB2, PB7), so you can leave the strip and motor connected while you reflash. The motor won't twitch during programming the way it can on the 85.
- ISP header for the 861: MOSI = pin 1, MISO = pin 2, SCK = pin 3, RESET = pin 10, VCC = pin 5, GND = pin 6.
- Same 512 bytes of RAM as the 85, so the `NUM_LEDS` limit is the same.

## Flashing

The ATtiny has no USB, so you need an ISP programmer: a USBasp, an Arduino Uno running the *ArduinoISP* example sketch ([see below](#flashing-with-an-arduino-as-the-programmer-arduino-as-isp)), or an FT232R USB-serial adapter ([see below](#flashing-with-a-33-v-ftdi-adapter-no-programmer)).

1. **Arduino IDE → Preferences → Additional boards URLs:**
   `http://drazzy.com/package_drazzy.com_index.json`
   Then install **ATTinyCore** from Boards Manager.
2. **Library Manager:** install **Adafruit NeoPixel**. This is needed for the ATtiny85 only; the 861 uses tinyNeoPixel, which comes with ATTinyCore.
3. **Tools menu:**
   - Board: `ATtiny25/45/85 (No bootloader)`, or `ATtiny261/461/861 (No bootloader)` for the 861
   - Chip: `ATtiny85`, or `ATtiny861` / `ATtiny861A`
   - Clock: `8 MHz (internal)`. NeoPixels need at least 8 MHz. The factory default is 1 MHz.
   - B.O.D.: `2.7 V`
   - millis()/micros(): `Enabled`
   - tinyNeoPixel port: `Port A` (ATtiny861 only, and the default). The 861 build uses ATTinyCore's bundled **tinyNeoPixel** library instead of Adafruit NeoPixel, because Adafruit's 8 MHz code can't drive port A and silently sends the strip data out of the wrong pin
   - Programmer: `USBasp` or `Arduino as ISP`
4. **Tools → Burn Bootloader**, once per chip. This doesn't install a bootloader. It sets the fuses for 8 MHz and BOD.
5. **Sketch → Upload Using Programmer.**

If the timing seems off by a factor of 8, you skipped step 4.

### Flashing with a 3.3 V FTDI adapter (no programmer)

A small FTDI USB-serial adapter can program the chip directly. avrdude drives the adapter's pins as plain GPIO (FT232R *synchronous bit-bang*) and wiggles the ISP lines itself. You don't need a USBasp or a second Arduino.

![programming with an FTDI adapter](docs/programming-ftdi.svg)

**Check the adapter chip first.** This only works with an **FT232R / FT232RL**: genuine FTDI, USB ID `0403:6001`. Adapters built on a CH340, CP2102 or PL2303 look the same but can't bit-bang. With one of those, use *Arduino as ISP* instead. To check on a Mac, plug the adapter in and run:

```sh
system_profiler SPUSBDataType | grep -B2 -A6 -i "0x0403"
```

#### Wiring

| Adapter pin | ATtiny861 | ATtiny85 | Role |
|---|---|---|---|
| GND | pin 6 GND **and** pin 16 AGND | pin 4 | ground |
| VCC (3.3 V) | pin 5 VCC **and** pin 15 AVCC | pin 8 | powers the chip while programming |
| DTR | pin 1 PB0 (MOSI) | pin 5 PB0 | data to the chip |
| RXD | pin 2 PB1 (MISO) | pin 6 PB1 | data from the chip |
| TXD | pin 3 PB2 (SCK) | pin 7 PB2 | clock |
| CTS | pin 10 PB7 (RESET) | pin 1 | reset |

Put a 100 nF cap across VCC/GND (pins 5 and 6) close to the chip.

- **TXD and RXD are not crossed** the way they are for serial. Here they're just GPIO pins with new jobs.
- This mapping is a custom one defined in [`firmware/ft232r6.conf`](firmware/ft232r6.conf). avrdude's stock `ft232r` programmer needs RTS, which the 6-pin header doesn't break out.
- **Program the chip on a breadboard.** Pull it from its socket on the Breather board first. The adapter's 3.3 V output can only supply about 50 mA, and on the Breather board the VCC rail also feeds the strip and the 1000 µF C2.
- **Measure the adapter's VCC pin with a multimeter before connecting it.** Some "3.3 V" adapters and cables put 5 V on VCC and only run the I/O at 3.3 V. The bare chip is fine at 3.3 V or 5 V, but if VCC reads 5 V, set the adapter's jumper to 5 V so the I/O levels match.

#### Steps

You need avrdude 7.0 or newer. The copy that comes with current Arduino IDE / Arduino AVR boards installs works (8.0, with FTDI support), and so does `brew install avrdude`. The script finds either one.

1. Do steps 1 to 3 from [Flashing](#flashing) above: ATTinyCore, the NeoPixel library, and the board, chip and clock settings. You don't need to choose a programmer.
2. **Sketch → Export Compiled Binary.** This writes the `.hex` under `firmware/breather/build/`.
3. Wire the adapter to the chip as shown above and plug it in.
4. Check that avrdude can talk to the chip:
   ```sh
   firmware/flash-ftdi.sh check
   ```
   Look for `Device signature = 1E 93 0D` (ATtiny861). An ATtiny85 shows `1E 93 0B`.
5. Set the fuses, once per chip. This replaces **Burn Bootloader**: internal 8 MHz with no divide-by-8, and brown-out detection at 2.7 V.
   ```sh
   firmware/flash-ftdi.sh fuses
   ```
6. Upload the firmware:
   ```sh
   firmware/flash-ftdi.sh flash               # newest .hex under firmware/breather/build
   firmware/flash-ftdi.sh flash path/to.hex   # or a specific file
   ```

For an ATtiny85, prefix each command with `PART=t85`. Without the script, the same thing is
`avrdude -C +firmware/ft232r6.conf -c ft232r6 -P usb -p t861 -U flash:w:breather.ino.hex:i`. If you use the Arduino copy of avrdude, add `-C <its etc/avrdude.conf>` first.

#### Troubleshooting

| Message | Fix |
|---|---|
| `cannot open ftdi device: device not found` | The adapter isn't an FT232R, it isn't plugged in, or the USB cable is charge-only |
| `unable to claim usb device` | macOS's built-in FTDI serial driver has the adapter. Run the command with `sudo`. On Windows, use Zadig to switch the adapter to the libusbK driver |
| `initialization failed, rc=-1` or signature `00 00 00` / `FF FF FF` | Check the wiring, especially MISO and RESET, and that the chip has power. Then try `SLOW=1 firmware/flash-ftdi.sh check`. A brand-new chip runs at 1 MHz, so the ISP clock has to be slow until `fuses` has run |
| Signature `1E 93 0B` while targeting `t861` | That's an ATtiny85. Use `PART=t85` |


### Flashing with an Arduino as the programmer (Arduino as ISP)

Any Uno or Nano can act as the ISP programmer. You load the *ArduinoISP* example sketch onto it, and the Arduino IDE then uploads to the ATtiny through it.

![programming with an Arduino](docs/programming-arduino.svg)

#### Wiring

| Arduino Uno / Nano | ATtiny861 | ATtiny85 | Role |
|---|---|---|---|
| 5V | pin 5 VCC **and** pin 15 AVCC | pin 8 | power |
| GND | pin 6 GND **and** pin 16 AGND | pin 4 | ground |
| D11 | pin 1 PB0 (MOSI) | pin 5 | data to the chip |
| D12 | pin 2 PB1 (MISO) | pin 6 | data from the chip |
| D13 | pin 3 PB2 (SCK) | pin 7 | clock |
| D10 | pin 10 PB7 (RESET) | pin 1 | reset |

Then add these:

- **10 µF electrolytic between the Arduino's own RESET pin and GND**, + leg to RESET. Without it, the Arduino resets itself every time the IDE opens the port and the upload fails. Fit it **after** uploading ArduinoISP, and take it off when you want to reprogram the Arduino normally.
- **100 nF across the ATtiny's VCC/GND** (pins 5 and 6 on the 861), close to the chip.
- Optional status LEDs, each with a ~1 kΩ resistor to GND: D9 heartbeat (slow pulse means ArduinoISP is running), D8 error, D7 programming.

The target's RESET goes to **D10**. Don't wire it to the Arduino's RESET pin.

As with the FTDI adapter, program the chip **on a breadboard**, not in the Breather board. The Uno's 5 V would also feed the strip and C2. The bare chip is fine at 5 V.

**Other boards:** a Leonardo, Micro or Mega doesn't have SPI on D11 to D13. On those, take MOSI, MISO and SCK from the 6-pin ICSP header in the middle of the board. RESET still goes to D10.

#### Steps

1. **Turn the Arduino into a programmer.** With *nothing* connected to it, choose **File → Examples → 11.ArduinoISP → ArduinoISP**. Set Board to *Arduino Uno* (or *Nano*), choose its port, and upload it normally.
2. Unplug USB, wire up the ATtiny as above, and fit the 10 µF cap. Plug back in.
3. Set the **Tools** menu for the ATtiny as in [Flashing](#flashing) step 3: board, chip `ATtiny861`, clock `8 MHz (internal)`, B.O.D. `2.7 V`. Then set:
   - **Programmer: `Arduino as ISP`.** Not *ArduinoISP*, which is a different, USB-based programmer.
   - **Port:** the Arduino's port. It stays selected even though you're targeting the ATtiny.
4. **Tools → Burn Bootloader**, once per chip. This sets the fuses for 8 MHz.
5. **Sketch → Upload Using Programmer.** A plain *Upload* would fail.

From the command line, the equivalent is
`avrdude -c stk500v1 -b 19200 -P /dev/cu.usbmodemXXXX -p t861 -U flash:w:breather.ino.hex:i`
(`ls /dev/cu.usb*` shows the port). Add `-U lfuse:w:0xE2:m -U hfuse:w:0xDD:m -U efuse:w:0xFF:m` once to set the fuses.

#### Troubleshooting

| Symptom | Fix |
|---|---|
| `stk500_getsync(): not in sync: resp=0x00` or `0x15` | The 10 µF cap is missing or backwards, or the Arduino doesn't have ArduinoISP on it. If the heartbeat LED on D9 isn't pulsing, re-upload ArduinoISP *without* the cap |
| `Device signature = 0x000000` / `0xffffff` | Check the wiring (D12/MISO and D10/RESET are the usual culprits) and that the ATtiny has power, including AVCC and AGND on the 861 |
| `Expected signature for ATtiny861 is 1E 93 0D` but it reads `1E 93 0B` | That's an ATtiny85. Change Chip in the Tools menu |
| It uploaded, but the breathing is 8× too slow | Burn Bootloader didn't run. Do step 4 |

## Configuration

All settings are `#define`s at the top of `breather.ino`:

| Setting | Default | What it does |
|---|---|---|
| `NUM_LEDS` | `5` | LEDs on the strip. Each LED uses 3 bytes of RAM out of 512, so stay under about 100 |
| `INHALE_MS` / `EXHALE_MS` | `5500` | Breath timing. Set them separately for something like 4 s in / 6 s out |
| `COLOR_R/G/B` | `0, 60, 255` | Breath colour |
| `BRIGHTNESS` | `80` | Overall brightness (0–255). **This setting matters most for battery life** |
| `BUZZ_MS` | `120` | Length of each vibration pulse |
| `MOTOR_POWER` | `255` | PWM duty for the motor. Try `150` to `200` if a 3 V motor feels harsh on a 4.5 V+ supply. Both motor pins (85: PB0, 861: PB5) are PWM pins |
| `EASING` | `0` | `1` = smoothstep: the fill starts and ends slowly, which feels more like a real breath |
| `LOW_BATT_CHECK` / `LOW_BATT_MV` | `1` / `3400` | The strip turns amber when the supply drops below this voltage |

The leading LED fades in by fractions, so the fill moves smoothly instead of jumping one LED at a time.

**Long strips:** the NeoPixel `show()` call pauses interrupts. With more than about 30 LEDs, `millis()` starts to lose ticks and the breaths run slightly long. Raise `FRAME_MS` or shorten `INHALE_MS`/`EXHALE_MS` a little to compensate. A stopwatch over 10 cycles is the easiest way to check.

## Batteries

### Constraints

| Part | Supply range |
|---|---|
| ATtiny85 / ATtiny861 @ 8 MHz | 2.7 – 5.5 V |
| WS2812B | 3.5 – 5.3 V (works down to about 3.3 V in practice, but blue dims near empty) |
| Coin motor | Rated 3 V. Fine up to about 5 V in short pulses |

So the target is **about 3.5 to 5 V, with no regulator**. Everything runs straight off the battery.

### Power budget (8 LEDs, `BRIGHTNESS 80`, blue)

| Load | Average current |
|---|---|
| Lit LEDs: about 6 mA each at this brightness, about half the strip lit on average | ~24 mA |
| WS2812B idle draw, about 0.7 mA per LED **even when dark** | ~6 mA |
| ATtiny85 / 861 @ 8 MHz | ~4 mA |
| Motor: about 80 mA × 2 × 120 ms per 11 s cycle | ~2 mA |
| **Total** | **~35 mA** |

Peak current is about 150 mA, with the strip full and the motor on.
Brightness scales roughly linearly: `BRIGHTNESS 40` cuts the LED share in half.

### Recommended options

| Option | Voltage | Runtime @ 35 mA | Verdict |
|---|---|---|---|
| **1S LiPo 500–1000 mAh + TP4056 USB-C charger board** (with DW01 protection) | 4.2 → 3.4 V | 14 – 28 h | ⭐ **Best for the case.** Flat, rechargeable, USB-C. Blue fades a little near empty, which is when the amber low-battery warning shows up |
| **3×AA alkaline** | 4.8 → 3.3 V | ~55 h | ⭐ Easiest. Very forgiving, cheap, no charging circuit |
| **3×AAA alkaline** | 4.8 → 3.3 V | ~25 h | Smaller than AA, still simple |
| **4×AA / AAA NiMH** (Eneloop) | 5.6 fresh, then ~4.8 for most of the discharge | ~55 h (AA) | Good rechargeable choice. 5.6 V right off the charger is above spec, so let them rest a few minutes first |
| **USB 5 V / power bank** | 5 V | — | Works electrically, **but most power banks switch off** below about 50–100 mA. Fine from a wall USB adapter |

### Don't use

- **4×AA alkaline (6 V).** It's over the limit for both the WS2812B and the ATtiny. You'll damage parts.
- **9 V battery.** It needs a regulator, wastes most of its energy, and has little capacity.
- **CR2032 coin cell.** 3 V is too low for the LEDs, and its high internal resistance can't supply the motor or LED peaks. It will brown out and reset.
- **Bare 18650 or LiPo cells with no protection board.** Use a protected cell or a TP4056+DW01 module. Over-discharging a LiPo ruins it, and the firmware's amber warning doesn't cut power.

### LiPo wiring notes

```
LiPo + ──▶ TP4056 B+      TP4056 OUT+ ──▶ SW1 ──▶ VCC rail
LiPo − ──▶ TP4056 B−      TP4056 OUT− ──▶ GND rail
```

Use the TP4056 module version with **OUT+/OUT−** pads, which has the DW01 protection chip, not the bare 4-pin version. Charge with the switch either on or off. Some modules don't charge properly under load, so switch it off if charging seems to stall.

### Calibrating the low-battery warning

The ATtiny measures its own VCC against an internal 1.1 V reference that's only accurate to about ±10%. If the strip turns amber too early or too late, measure the real voltage with a multimeter and scale the constant `1125300UL` in `readVccMv()`:
`new = old × (real_mV / reported_mV)`.

## Assembly tips

- Wire C2 directly at the strip's input pads. It absorbs the current spikes that cause flicker and glitches.
- Keep the data wire under about 15 cm, and put R1 at the strip end.
- Hot glue or Kapton tape over the motor leads. The vibration fatigues thin wires over time.
- The motor is easier to feel if it's glued to the inside wall of the case where your hand rests, not floating loose.

## Case

`case/` holds a two-part snap-fit enclosure, the "Breathing Stone": a base and a lid that clicks onto it. It's about **98 × 42 × 32 mm**, sized for a 1S LiPo pouch cell, a small perfboard and the 5-LED strip.

| File | What |
|---|---|
| `breathing_case.scad` | Editable source (OpenSCAD). All the measurements are variables at the top |
| `breathing_case_base.stl` | Base, ready to print |
| `breathing_case_lid.stl` | Lid, already flipped upside down for printing |

### How it works

- **Base:** a bay for the battery, with side stops, and a 34 mm electronics bay for the perfboard. A low divider with a wire notch separates them. One long side has slots for a USB-C charging port and a slide switch.
- **Motor ring:** a low ring on the floor of the electronics bay, against the long wall *without* the slots, locates the 10 mm coin motor. Glue the motor flat inside it. Your palm rests on the floor, so that's where the buzz is felt best. A gap in the ring lets the wires out toward the board.
- **Lid as a light bar:** the strip lives in the lid, not the base. Two rails on the underside of the lid form a channel. Push the strip in from below, LEDs facing up, until it clicks past small bumps. A dab of hot glue holds it for good. Ledges stop the strip 4 mm below the top. That gap blends the 5 LEDs into one smooth bar instead of 5 dots.
- **The glow:** most of the lid top is 2.4 mm thick and stays fairly dark. Only an 85 × 10.5 mm stripe over the strip is thinned to 0.8 mm, so just that stripe lights up.
- **Snap fit:** a low collar rises around the top of the base. Small ridges inside the lid click into grooves on the collar. Matching notches on the base and lid let you pry it open with a fingernail.

### Printing

- **White filament.** The thin stripe has to let the light through.
- **0.2 mm layers, no supports.** The lid prints top-down, so its outer face comes out smooth, and its 45° edge chamfer doesn't need supports.
- Infill barely matters, because the walls are mostly solid.

### Editing

**OpenSCAD** (free) is the best tool for this. The `.scad` file is a short program: change a number, render with F6, and export a new STL. It's also plain text, so changes show up in git, and Claude Code can edit it. To export each part from the command line:

```sh
openscad -D 'part="base"' -o case/breathing_case_base.stl case/breathing_case.scad
openscad -D 'part="lid"'  -o case/breathing_case_lid.stl  case/breathing_case.scad
```

The `part` setting can be `"base"`, `"lid"` or `"both"`. `"both"` is a preview with the lid floating above the base.

**Tinkercad** can import the STLs for quick changes, like cutting an extra hole or adding text. It can't open the `.scad` file, though, so those changes don't carry back to the editable source.

Settings you're most likely to change:

| Setting | Default | What it does |
|---|---|---|
| `batt` | `[50, 34, 10]` | Battery length × width × thickness. Assumes a 103450 cell, so **measure yours** |
| `strip_len`, `strip_w`, `strip_h` | `85`, `12.5`, `4.5` | Size of the strip in its silicone sleeve. The channel has only 0.2 mm of clearance per side, so **measure before printing** |
| `diffuse_gap` | `4` | Gap from the LEDs to the lid top. If you still see 5 dots, raise it to 5 or 6 |
| `skin_t` | `0.8` | Thickness of the glowing stripe. Use 0.6 for brighter, 1.0 for smoother |
| `bead` | `0.45` | Snap ridge height. If the lid is too tight or loose, change it 0.1 at a time |
| `usb_*`, `sw_*` | | Size and height of the USB-C and switch slots |
| `motor_ring`, `motor_d`, `motor_off` | `true`, `10`, `[0, 12]` | Turns the motor ring on or off, sets the motor diameter, and sets where the ring sits, measured from the middle of the electronics bay |
| `led_mode` | `"channel"` | `"float"` switches to the earlier design, where the whole lid is thin and glows, with ripple rings inside |

### Check before printing

- **Battery size.** The 103450 size was guessed from a photo.
- **Strip sleeve size.** The channel is a tight fit.
- **Charging board.** The USB-C slot assumes a TP4056 module, with OUT+/OUT− protection. See [LiPo wiring notes](#lipo-wiring-notes).
- **Electronics bay.** It has to fit the perfboard with the 20-pin ATtiny861 in a socket (about 25 mm long), plus the transistor, diode and capacitors. The motor ring takes a 13 mm band along one side of the bay, leaving about 24 mm of width for the board.

### Still to do

- **Reprogramming access.** The chip is reached by opening the lid: either pull it from its socket, or break out the 6 ISP lines (VCC, GND, and pins 1, 2, 3, 10) to a small header on the perfboard.
