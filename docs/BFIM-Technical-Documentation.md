# BFIM Technical Documentation

**Revision:** 0.1  
**Date:** 25 December 2026  
**Status:** Preliminary design specification; not hardware-validated.

## 1. Abstract

The Bootloader and Firmware Integrity Manager (BFIM) is a hardware security gateway. It receives firmware from a PC, stores the package in external SPI flash, verifies package structure, integrity, authenticity and version policy, and programs a protected ATmega328P target through ISP only after validation. The ESP32 controls target RESET. On any verification, programming or read-back failure, the target must remain held in reset.

## 2. Objectives

- Reject corrupted firmware packages.
- Reject packages without a valid signature from an authorized signing key.
- Apply a firmware-version / anti-rollback policy.
- Keep the target MCU in reset until programming and read-back verification succeed.
- Present status through OLED, LEDs and buzzer.
- Keep the signing private key on the PC; store only the verification public key in the ESP32.

## 3. System components

| Module | Part | Role |
|---|---|---|
| Boot manager | ESP32 DevKit V1 / ESP32-WROOM-32 | Serial reception, verification, ISP programming, reset interlock |
| Target | ATmega328P-PU DIP-28 | Protected application MCU |
| External storage | Winbond W25Q32JV, 32 Mbit / 4 MB | Firmware package storage |
| Display | SSD1306 128×64 I²C OLED | Status output |
| Driver | 2N2222 NPN | Buzzer low-side switch |
| Alert | TMB12A05, 5 V active buzzer | Audible status |
| Host | PC / laptop | Build, package, sign and upload firmware |

## 4. Functional sequence

1. Host compiles the ATmega application image.
2. Host builds a package with a versioned manifest and firmware image.
3. Host signs the precisely defined package fields / firmware digest using ECDSA P-256.
4. Host transfers the package over USB serial.
5. ESP32 asserts target RESET and stores the package in W25Q32.
6. ESP32 validates manifest format, image length and address bounds.
7. ESP32 checks CRC-32, computes SHA-256 and verifies the signature using its trusted public key.
8. ESP32 applies the accepted-version policy.
9. If all checks pass, ESP32 programs the target through ISP.
10. ESP32 reads back target flash and compares it with the approved image.
11. ESP32 releases RESET only after every required check succeeds. Otherwise it keeps RESET asserted and reports failure.

## 5. Proposed ESP32 GPIO map

These are proposed assignments and must be validated against the exact DevKit V1 board, module pinout and boot-strapping requirements. Use the current map below; older GPIO5/GPIO12 assignments are obsolete.

| ESP32 GPIO | Signal | Destination |
|---|---|---|
| GPIO18 | SPI SCK | W25Q32 pin 6 CLK |
| GPIO19 | SPI MISO | W25Q32 pin 2 DO |
| GPIO23 | SPI MOSI | W25Q32 pin 5 DI |
| GPIO17 | SPI CS | W25Q32 breakout CS |
| GPIO21 | I²C SDA | SSD1306 SDA |
| GPIO22 | I²C SCL | SSD1306 SCL |
| GPIO13 | ISP MOSI | ATmega pin 17 PB3/MOSI |
| GPIO35 | ISP MISO | ATmega pin 18 PB4/MISO |
| GPIO14 | ISP SCK | ATmega pin 19 PB5/SCK |
| GPIO4 | Target reset control | Reviewed reset driver to ATmega pin 1 RESET |
| GPIO25 | Power LED | LED + 330 Ω series resistor |
| GPIO26 | Verify LED | LED + 330 Ω series resistor |
| GPIO33 | Program LED | LED + 330 Ω series resistor |
| GPIO27 | Error LED | LED + 330 Ω series resistor |
| GPIO16 | Buzzer driver | NPN low-side driver through base resistor |
| GPIO32 | Verify button | Normally-open switch to GND; active-low input |

GPIO35 is input-only and is suitable for ISP MISO, not output signals. Confirm that all selected GPIOs are exposed and safe for the board boot mode.

## 6. Electrical design notes

### Supply and grounding

- User has a 5 V, 1 A (5 W nominal) adapter. Treat as a staged bring-up source, not yet as the final all-load supply.
- Proposed domains: +5V_INPUT for the DevKit's documented 5 V input and a confirmed 5 V buzzer; +3V3_LOGIC from a separate regulator for ATmega328P, W25Q32JV and only a verified 3.3 V OLED module.
- Keep +3V3_LOGIC separate from the DevKit's onboard +3V3_ESP rail; share ground and connect compatible 3.3 V signals only. Do not tie two regulator outputs together.
- The ATmega328P at 3.3 V / 8 MHz is within the datasheet speed-grade envelope; confirm fuses and clock source before programming. W25Q32JV IC supply is 2.7–3.6 V.
- Espressif recommends a 3.3 V supply capable of at least 500 mA for ESP32 design. Do not assume the DevKit 3V3 pin can supply every peripheral.
- Do not apply 5 V to W25Q32 VCC or ESP32 GPIOs. Inspect the flash breakout and OLED module before choosing their supply connections.
- A 5 V / 2 A regulated adapter is the preferred final prototype supply for margin, but confirm actual buzzer current and measured load before freezing the budget.
- Avoid simultaneous USB and external 5 V powering unless the exact DevKit power-path isolation is verified.

### W25Q32JV connections

| Pin | Signal | Proposed connection |
|---:|---|---|
| 1 | /CS | GPIO17; pull-up only if not already fitted on the breakout |
| 2 | DO | GPIO19 |
| 3 | /WP | 10 kΩ pull-up to 3.3 V |
| 4 | GND | Common GND |
| 5 | DI | GPIO23 |
| 6 | CLK | GPIO18 |
| 7 | /HOLD | 10 kΩ pull-up to 3.3 V |
| 8 | VCC | 3.3 V; 100 nF local decoupling |

Confirm pin numbering and electrical limits against the exact W25Q32JV package datasheet.

### ATmega328P-PU DIP-28

| Pin | Signal | Proposed connection |
|---:|---|---|
| 1 | RESET | Reset-control circuit; 10 kΩ pull-up to 3.3 V |
| 7 | VCC | 3.3 V |
| 8 | GND | Common GND |
| 17 | PB3/MOSI | GPIO13 |
| 18 | PB4/MISO | GPIO35 |
| 19 | PB5/SCK | GPIO14 |
| 20 | AVCC | 3.3 V |
| 22 | GND | Common GND |

Place 100 nF decoupling close to VCC and AVCC. Confirm fuse / clock configuration; do not assume a used MCU retains factory fuse settings.

### OLED and user interface

- OLED VCC to 3.3 V, GND to common GND, SDA to GPIO21, SCL to GPIO22.
- Each LED needs its own 330 Ω series resistor.
- Button: GPIO32 to normally-open button to GND; enable internal pull-up or provide a documented external pull-up.
- Buzzer: positive to 5 V; negative to 2N2222 collector; emitter to GND; GPIO16 to base through the verified base resistor. Verify transistor pinout for the exact manufacturer and package.

## 7. Package and memory layout

Package v1 is stored as one contiguous byte stream beginning at W25Q32 address 0x000000: 68-byte unsigned header, 64-byte raw ECDSA P-256 signature, then image bytes. The package length is exactly 132 + image_length. The maximum image length is provisionally 32768 bytes, so the maximum package occupies 32900 bytes. See [package format and transport specification](package-format-and-transport.md).

The 32768-byte image limit assumes direct ISP programming of the full ATmega328P flash. Confirm the actual bootloader reservation, fuse settings and application memory map before release; reduce the limit if any flash region is reserved.

## 8. Security model

- **CRC-32:** detects common accidental corruption; it does not authenticate firmware.
- **SHA-256:** computes a cryptographic digest over the defined signed content.
- **ECDSA P-256:** verifies that the package was signed by the holder of the trusted private key.
- **Version policy:** checks a firmware version against a minimum. This is not secure anti-rollback until the minimum is stored in protected monotonic state; rewritable W25Q32 storage alone is insufficient.
- **Fail-closed reset interlock:** target remains in reset on package, verification, programming or read-back failure.

The private signing key must remain on the host PC in protected storage. Only the public key should be embedded in the ESP32. For robust anti-rollback, do not rely solely on a version counter in rewritable external SPI flash; use protected monotonic storage or an equivalent trusted mechanism.

## 9. Preliminary bill of materials

| Qty | Component | Specification |
|---:|---|---|
| 1 | ESP32 development board | ESP32 DevKit V1 / ESP32-WROOM-32 |
| 1 | Target MCU | ATmega328P-PU DIP-28 |
| 1 | SPI flash | Winbond W25Q32JV, 32 Mbit / 4 MB |
| 1 | OLED | SSD1306 128×64 I²C |
| 1 | NPN transistor | 2N2222 |
| 1 | Active buzzer | TMB12A05, 5 V |
| 2 | Green LED | Indicator |
| 1 | Yellow LED | Indicator |
| 1 | Red LED | Indicator |
| 4 | LED resistor | 330 Ω |
| 1 | Base resistor | 1 kΩ |
| 4+ | Pull-up resistors | 10 kΩ; exact count depends on final schematic |
| 3+ | Decoupling capacitors | 100 nF; final count depends on power design |
| 1 | Push button | 6×6 mm normally-open tactile |
| 2 | Breadboard | 830-point |
| As needed | Jumper wires | Suitable male/female types |

The BOM is preliminary. Final quantities must come from the reviewed schematic, including W25Q32 /CS, /WP and /HOLD pull-ups, target RESET pull-up, optional button pull-up, LED resistors and all decoupling capacitors.

## 10. Software requirements

### Host PC

- Python 3
- Python packages: `cryptography`, `pyserial`
- AVR-GCC toolchain for compiling ATmega firmware
- AVRDUDE for AVR device operations where required
- Visual Studio Code (optional editor)

Install Python packages:

```bash
python -m pip install cryptography pyserial
```

### ESP32

- Arduino IDE 2.x or compatible build environment
- ESP32 Arduino core compatible with the selected board
- Adafruit SSD1306 and Adafruit GFX
- SPI and Wire
- ESP32 mbedTLS APIs for SHA-256 and ECDSA P-256

Pin exact toolchain and library versions after a reproducible build is established.

## 11. Implementation milestones

- [ ] Confirm exact components and manufacturer datasheets.
- [ ] Complete and electrically review the schematic.
- [ ] Validate power rails and fail-safe reset interlock.
- [ ] Bring up ESP32, OLED and indicators.
- [ ] Validate W25Q32 read / erase / write operations.
- [ ] Specify manifest and package format.
- [ ] Implement host package generation, signing and serial transfer.
- [ ] Implement ESP32 package bounds, CRC, SHA-256, ECDSA and version checks.
- [ ] Implement ATmega ISP programming.
- [ ] Implement target flash read-back verification.
- [ ] Test all negative / fail-closed cases.
- [ ] Complete PCB, enclosure and repeatable test documentation.

## 12. Verification plan

| Test | Expected behavior |
|---|---|
| Valid package and trusted signature | Verification passes; programming may proceed |
| Firmware byte modified | Digest / signature check fails |
| Invalid signature or wrong key | Reject package |
| Truncated or oversized package | Reject before programming |
| Unsupported / older version | Reject according to version policy |
| SPI flash read/write mismatch | Block programming |
| ISP programming error | Keep target in reset |
| Read-back mismatch | Keep target in reset |
| Power interruption during update | On restart, do not release target until valid firmware is verified |

Record test inputs, expected and observed results, serial logs, firmware versions and pass/fail status. Do not mark a test passed until executed on hardware.

## 13. Risks and open decisions

1. The design is not yet implemented or hardware validated.
2. Concept illustrations are not manufacturing-ready schematics.
3. GPIO assignments and boot-strapping behavior require board-specific review.
4. The target reset circuit must assert reset by default during ESP32 reset, boot and power loss.
5. The package manifest and signed-byte definition must be frozen before implementation.
6. Secure anti-rollback requires protected monotonic state.
7. ATmega clock fuses and ISP clock rate must be confirmed.
8. The exact 2N2222 pinout and buzzer characteristics must be checked.

## 14. Acceptance criteria

A prototype demonstration requires evidence that it accepts valid signed packages, rejects corrupted / unsigned / wrong-key / oversized / rollback packages, programs the target through ISP, verifies programmed contents by read-back, releases RESET only after success, and remains fail-closed on all tested failures.

## 15. Datasheets to consult

- Espressif ESP32-WROOM-32 datasheet and hardware design guidelines.
- Winbond W25Q32JV datasheet.
- Microchip ATmega328P datasheet and serial programming specification.
- SSD1306 controller and exact OLED module documentation.
- Exact manufacturer datasheets for 2N2222 and TMB12A05.
- Documentation for the selected ESP32 Arduino core and mbedTLS API.

---
Prepared from project discussions dated 25 December 2026. All proposed values and connections require review against manufacturer datasheets and a final schematic before assembly.


## 16. Engineering diagrams

The repository contains original, version-controlled SVG engineering visuals:

![System architecture](images/bfim-system-architecture.svg)

![Firmware update sequence](images/bfim-update-sequence.svg)

![Hardware interface map](images/bfim-hardware-interfaces.svg)

![Preliminary power domains](images/bfim-power-domains.svg)

These are explanatory diagrams, not a tested circuit or wiring authorization. See [the visual asset index](images/README.md). Replace or supplement them with reviewed KiCad exports and actual prototype photographs after those artifacts exist.

## 17. Current implementation and evidence status — 25 December 2026

- The Python host reference utility implements P-256 development key generation, BFIM package creation/inspection/verification and BFTR serial upload.
- Seven host unit tests passed in GitHub Actions run #1 (run ID 51712442520). This proves host-side tests only.
- The ESP32 Arduino sketch remains a fail-closed scaffold; it has not been established as a complete receiver, flash driver, cryptographic verifier or ISP programmer.
- ATmega328P-PU and W25Q32 breakout remain unpurchased.
- User-reported supply is a 5 V DC, 1 A adapter with a barrel connector. The user intends to cut the connector and solder male header pins. Polarity and cable conductor identification must be measured before use; keep the adapter unplugged while cutting/soldering and insulate joints separately.
- The hardware GPIO map, reset interlock and power-domain design remain preliminary and unvalidated.

For assembly staging, see [bring-up and assembly plan](bring-up-and-assembly-plan.md). Use the [test report template](test-report-template.md) for evidence and the [prototype release checklist](release-checklist.md) before declaring a demonstration release.
