# BFIM Hardware Bring-up and Assembly Plan

**Status:** Staged plan only. Physical wiring is blocked until the schematic, supply and reset interlock have been reviewed.

## 1. Purpose

This document sets out the order for building BFIM without powering an unreviewed circuit that combines several modules. It is not a point-to-point wiring guide.

## 2. Procurement and identification gate

Before assembly, record:
- Exact ESP32 DevKit V1 board revision and ESP32-WROOM-32 module marking.
- ATmega328P-PU marking, package, provenance and whether it is blank or previously programmed.
- W25Q32 breakout top/bottom photographs, header labels, IC marking, regulator/level-shifter markings and pull-up network.
- OLED module marking, supply rating and I²C pull-up voltage.
- Buzzer part number, rated voltage and measured/maximum current.
- NPN transistor manufacturer, package and pinout.
- Adapter label, polarity, unloaded output and loaded output.

Do not assume module header order or wire polarity from colour or from a photograph of another seller's board.

## 3. Power preparation gate

User-reported supply: 5 V DC, 1 A, barrel connector. User plans to cut the connector and solder male header pins.

Required precautions:
1. Unplug the adapter from mains before cutting or soldering.
2. Use a multimeter in DC-voltage mode to identify barrel centre/outer polarity before cutting.
3. Verify the cable conductors by measurement; do not rely on wire colours.
4. After cutting, insulate each conductor and solder joint separately with suitable insulation/strain relief.
5. Label the conductors only after polarity has been measured.
6. Measure output voltage again before connecting any circuit.
7. Use a protected terminal or keyed connector where possible; exposed male headers can short.
8. Do not connect the supply to a breadboard until the power path, polarity and voltage have been reviewed.

The 5 V / 1 A adapter is only a candidate for staged bring-up with nonessential loads disabled. It is not approved as the final all-load supply. Final source selection requires a measured load budget.

## 4. Design review gate

- Review all power domains and regulator output current, transient response and thermal margin.
- Confirm no 5 V signal reaches ESP32 GPIOs or W25Q32 IC pins.
- Confirm the W25Q32 breakout VCC rating and signal-level architecture.
- Confirm OLED VCC and I²C pull-up voltage.
- Confirm target VCC/AVCC, oscillator/fuses and ISP SCK relationship.
- Review the hardware-default reset interlock for ESP32 power-off, reset, boot, crash and power sequencing.
- Verify transistor pinout and buzzer driver current.
- Reconcile the complete BOM from the final schematic.
- Run KiCad ERC and arrange an independent review.

## 5. Staged bring-up sequence

Proceed only after the design review gate is passed. Power down before changing any wiring.

1. **Supply-only check:** measure the unloaded and loaded rails; check polarity, ripple and current limit.
2. **ESP32-only check:** power the DevKit using its documented input path; verify boot and serial logs.
3. **Display check:** add the OLED only after voltage and pull-up compatibility are confirmed.
4. **Indicator check:** add current-limited LEDs and verify GPIO behaviour at reset/boot.
5. **Reset interlock check:** test with a dummy load or meter before connecting the ATmega; demonstrate the default asserted state across all power sequences.
6. **Flash check:** inspect breakout and verify voltage at the flash IC; read JEDEC ID, then perform bounded erase/write/read-back tests.
7. **ATmega identification:** verify supply and reset behaviour; read signature and fuses before changing configuration.
8. **ISP check:** confirm ISP SCK is safe for the actual target clock; read signature and program a harmless test image.
9. **Integrated test:** only after each subsystem passes, integrate receiver, package validation, programming and read-back.

## 6. Evidence capture

For every stage save:
- Date and hardware revision.
- Exact component/module markings.
- Wiring/schematic revision.
- Supply voltage and current measurements.
- ESP32 serial output and relevant logs.
- Flash JEDEC ID and test patterns.
- ATmega signature/fuse readout (do not publish sensitive production data).
- Photographs of actual assembly.
- Expected result, observed result and pass/fail/blocked status.

## 7. Stop conditions

Disconnect power immediately if a component heats unexpectedly, supply polarity is uncertain, rail voltage is out of range, the ESP32 resets repeatedly, a GPIO is exposed to 5 V, the target reset safe state is not guaranteed, or module pin labels do not match the reviewed drawing.
