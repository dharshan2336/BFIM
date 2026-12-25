# BFIM Hardware Design Baseline — ESP32-WROOM-32

**Revision:** 0.1 — preliminary engineering baseline  
**Date:** 25 December 2026  
**Status:** Proposed pin allocation; not a wiring authorization until exact modules and reset circuit are checked.

## 1. Confirmed controller

- Controller board: ESP32 DevKit V1 carrying ESP32-WROOM-32.
- Target: ATmega328P-PU DIP-28.
- External package storage: Winbond W25Q32JV, 32-Mbit SPI NOR.
- UI: SSD1306 128×64 I²C OLED, status LEDs, push-button and active buzzer.

GPIO6–GPIO11 are reserved for module flash and must not be used. GPIO34–GPIO39 are input-only; GPIO35 is suitable for ISP MISO. The classic ESP32 strapping pins include GPIO0, GPIO2, GPIO5, GPIO12 and GPIO15; avoid using these for signals that may impose an unintended level during reset.

## 2. Revised GPIO allocation

This allocation avoids GPIO12 and avoids using strap pins for the newly assigned W25Q32 chip-select and buzzer. Confirm the exact DevKit board exposes these pins before wiring.

| ESP32 GPIO | Function | Connection |
|---|---|---|
| GPIO18 | SPI SCK | W25Q32 pin 6 CLK |
| GPIO19 | SPI MISO | W25Q32 pin 2 DO |
| GPIO23 | SPI MOSI | W25Q32 pin 5 DI |
| GPIO17 | SPI chip select | W25Q32 pin 1 /CS |
| GPIO21 | I²C SDA | SSD1306 SDA |
| GPIO22 | I²C SCL | SSD1306 SCL |
| GPIO13 | ISP MOSI | ATmega328P pin 17 PB3/MOSI |
| GPIO35 | ISP MISO | ATmega328P pin 18 PB4/MISO |
| GPIO14 | ISP SCK | ATmega328P pin 19 PB5/SCK |
| GPIO4 | Reset interlock release control | Q2 base driver through resistor; HIGH requests target release |
| GPIO25 | Power LED | LED with series resistor |
| GPIO26 | Verify LED | LED with series resistor |
| GPIO27 | Program LED | LED with series resistor |
| GPIO33 | Error LED | LED with series resistor |
| GPIO16 | Buzzer control | NPN low-side driver through base resistor |
| GPIO32 | Verify button | Normally-open switch to GND; active-low input |

Unused GPIOs remain unconnected in this baseline. Do not use GPIO6–GPIO11. GPIO34/35/36/39 are input-only; GPIO35 is used only as ISP MISO.

## 3. W25Q32JV breakout-module interface

The user confirmed this is a breakout module, not a bare IC. The module PCB may include pull-ups, a regulator, level shifters or only the flash IC and passive components. Do not assume its VCC pin accepts 5 V, and do not duplicate pull-ups until the exact board is inspected.

The Winbond W25Q32JV itself requires a 2.7–3.6 V supply. The manufacturer datasheet identifies the standard 8-pin signals as /CS, DO, /WP, GND, DI, CLK, /HOLD(or /RESET), and VCC. The breakout's external header labels and pin order are board-specific.

| Common breakout label | Connect to ESP32 DevKit V1 | Notes |
|---|---|---|
| CS / SS | GPIO17 | Active-low chip select |
| DO / SO / MISO | GPIO19 | Flash output to ESP32 input |
| DI / SI / MOSI | GPIO23 | ESP32 output to flash input |
| CLK / SCK | GPIO18 | SPI clock |
| GND | GND | Common ground |
| VCC | **Only after board inspection** | Determine whether header VCC is 3.3 V only or accepts a higher input via onboard regulator |

If the module exposes WP and HOLD pins, confirm whether the board already pulls them high. If not, pull them up to 3.3 V as specified by the chip datasheet. Do not leave these pins floating in standard SPI mode. Confirm whether the breakout contains level shifters; a 3.3 V flash IC is not 5 V tolerant simply because it is mounted on a module.

Use standard SPI mode and begin at a conservative clock rate during bring-up. Read the module silkscreen and inspect both sides before wiring. Exact module pin order remains unconfirmed.

## 4. ATmega328P-PU — DIP-28 target connections

| DIP pin | Signal | Connection |
|---|---|---|
| 1 | RESET | Q1 open-collector reset clamp; 10 kΩ pull-up to target VCC |
| 7 | VCC | Target regulated supply |
| 8 | GND | Common ground |
| 17 | PB3 / MOSI | ESP32 GPIO13 |
| 18 | PB4 / MISO | ESP32 GPIO35 |
| 19 | PB5 / SCK | ESP32 GPIO14 |
| 20 | AVCC | Target regulated supply |
| 21 | AREF | 100 nF to GND when using internal reference; confirm final analog design |
| 22 | GND | Common ground |

Place 100 nF decoupling capacitors close to pins 7 and 20. Join AVCC to the supply even if the ADC is not used. The target voltage and clock/fuse configuration must be selected together. For a conservative initial prototype, evaluate 3.3 V operation with the internal oscillator and a suitably slow ISP SCK; verify the exact datasheet speed-grade limits and the actual fuse state before programming. Never assume the chip is still at factory fuse settings.

## 5. Hardware-default reset interlock concept

**Required behaviour:** target RESET must be asserted when the ESP32 is unpowered, held in reset, booting, or has not explicitly authorized release.

A candidate two-transistor interlock:

- Q1: NPN clamp transistor; collector to ATmega RESET, emitter to GND.
- R1: 10 kΩ from Q1 base to target VCC. This biases Q1 ON by default and clamps target RESET low.
- R2: 10 kΩ from target RESET to target VCC.
- Q2: NPN control transistor; emitter to GND, collector to Q1 base.
- R3: 4.7 kΩ from ESP32 GPIO4 to Q2 base.
- R4: 100 kΩ from Q2 base to GND.
- ESP32 GPIO4 LOW or high-impedance: Q2 OFF, Q1 ON, target held in reset.
- ESP32 GPIO4 HIGH: Q2 ON, Q1 base pulled low, Q1 OFF, target RESET rises through R2.

This is a design concept, not a validated schematic. Verify transistor pinouts, saturation, leakage, reset rise/fall times, unpowered-domain behaviour and all power sequences. A supervisor or dedicated logic may be preferable after detailed review. Do not connect the target until the interlock has been reviewed and measured.

## 6. Power architecture — preliminary, not wiring authorization

**User-confirmed available source:** regulated adapter marked 5 V DC, 1 A (nominal maximum output 5 W). The adapter has a barrel connector. The user intends to cut the connector cable and solder male header pins. Polarity, conductor identity, regulation quality and transient response have not yet been measured. Keep the adapter unplugged from mains while cutting/soldering; do not infer polarity from wire colours; insulate each joint separately and label only after measurement.

### Proposed domains

| Domain | Loads | Preliminary implementation |
|---|---|---|
| +5V_INPUT | ESP32 DevKit 5V/VIN input (only via the board's documented input), buzzer positive supply if confirmed 5 V | One regulated 5 V input rail |
| +3V3_ESP | ESP32-WROOM-32 through the DevKit's onboard regulator or approved 3.3 V supply | Keep within board design; allow Wi-Fi transient current |
| +3V3_LOGIC | ATmega328P VCC/AVCC, W25Q32JV, OLED only if its module supports 3.3 V | Separate 3.3 V regulator from +5V_INPUT, rated at least 500 mA as a preliminary design target; verify actual load and thermal dissipation |
| GND | All logic and driver returns | Common ground; route buzzer return so its switching current does not disturb MCU ground |

The ATmega328P datasheet supports up to 8 MHz at 2.7–5.5 V, so 3.3 V with an 8 MHz clock is a valid candidate. The W25Q32JV IC supply range is 2.7–3.6 V. Espressif recommends a 3.3 V supply capable of at least 500 mA for an ESP32 design. The 3.3 V regulator for peripheral logic must not be confused with the DevKit's onboard ESP32 regulator.

### 5 V / 1 A source assessment

The adapter provides 5 W nominally. This is acceptable for initial staged bring-up if the buzzer is kept off and only one subsystem is added at a time, provided the adapter is genuine regulated 5 V and the board input is suitable. It is not yet approved as the final all-load supply: ESP32 Wi-Fi transmit peaks, the DevKit regulator losses, buzzer current and any peripheral regulator losses must be included in the measured power budget. A regulated 5 V / 2 A supply is the preferred procurement target for comfortable prototype margin, subject to the exact adapter and load measurements.

### Electrical constraints

- Do not power the same DevKit simultaneously from USB and its 5 V/VIN header unless the exact board's power-path isolation is verified; avoid back-feeding USB.
- Do not connect an external 3.3 V regulator output to the DevKit 3V3 pin while the onboard regulator is active. Keep +3V3_LOGIC separate from +3V3_ESP; connect grounds and only the required 3.3 V logic signals.
- Never connect +5V_INPUT to W25Q32 VCC or directly to ESP32 GPIO/flash signal pins.
- The W25Q32 breakout header's VCC input may differ from the IC's VCC; inspect its regulator and level-shifter topology before deciding how it is powered.
- OLED supply and I/O tolerance must be confirmed from its exact module. Do not assume every SSD1306 module is 3.3 V compatible.
- Buzzer current and transistor drive must be calculated from the exact part marking/datasheet. Do not size the driver or claim the 1 A adapter is sufficient until measured.
- Add local decoupling at each IC and bulk capacitance at regulator/load entry according to the final regulator datasheet and layout.
- Verify adapter polarity, voltage under load and ripple before connecting the ESP32.

**Status:** topology proposed; no regulator part number, wiring diagram or final current budget is approved yet. The exact adapter connector/polarity, OLED module rating and buzzer model/current remain to be confirmed.

## 7. Bring-up order

1. Inspect board/module markings and confirm pin labels.
2. Power the ESP32 alone and verify stable 3.3 V.
3. Assemble and measure the reset interlock separately before attaching the ATmega.
4. Verify default target RESET is low with ESP32 unpowered and during ESP32 reset/boot.
5. Verify GPIO4 release control works only after firmware authorization.
6. Connect ATmega supply and verify voltage at VCC and AVCC.
7. Read ATmega device signature using ISP at a conservative SCK.
8. Add W25Q32 and verify JEDEC ID, read, erase, write and read-back.
9. Add OLED, LEDs, button and buzzer after core power/reset interfaces are stable.

## 8. Blocking confirmations before final schematic

- Is W25Q32JV a bare 8-pin IC or a breakout module?
- What is the exact marking on the ATmega328P-PU package?
- Is the ATmega new/blank or previously programmed?
- Does the OLED module accept 3.3 V supply and logic?
- What is the exact active buzzer part/voltage/current?
- Which transistor package and manufacturer are available for Q1/Q2?

## 9. References

- ESP32-WROOM-32 datasheet: https://documentation.espressif.com/esp32-wroom-32_datasheet_en.pdf
- Espressif GPIO FAQ: https://documentation.espressif.com/projects/esp-faq/en/latest/software-framework/peripherals/gpio.html
- Microchip ATmega328P: https://www.microchip.com/en-us/product/ATmega328P
- Winbond W25Q32JV datasheet: https://devzone.nordicsemi.com/cfs-file/__key/support-attachments/beef5d1b77644c448dabff31668f3a47-0c4c655c5804440494198f0e003d1611/5810.W25Q32JV-RevI-05042021-Plus.pdf

---
**Engineering status:** GPIO assignment is a proposed baseline. No circuit has yet been electrically validated. Do not apply power to an assembled circuit solely from this document.


## 10. Component procurement status — 25 December 2026

**User-confirmed status:** All other BFIM components are already available. Only the following two components remain unpurchased:

| Component | Required specification | Procurement status | Design handling |
|---|---|---|---|
| Target MCU | ATmega328P-PU, DIP-28 | Not purchased | Keep target interface provisional; confirm exact package marking and fuse/clock state after receipt. |
| External SPI flash | W25Q32, 32-Mbit / 4 MB breakout module | Not purchased | Keep SPI signal mapping provisional; confirm board header order, VCC input, regulator, level shifting and pull-ups after receipt. |

Do not substitute an ATmega328PB, Arduino board or a different flash density without revising the design. Do not finalize target power/clock compatibility or flash breakout wiring solely from the component names. The user has confirmed the remaining components are available, but their exact module markings and electrical specifications still need review before final schematic approval.

**Next design work can proceed without these purchases:** power-domain calculations, reset-interlock design review, peripheral interface review, package-format specification and host/ESP32 software architecture. Physical target programming and external-flash validation remain blocked until the two components are obtained.
