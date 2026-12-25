# Hardware Design Notes

**Status:** Preliminary engineering baseline; not a validated schematic or wiring authorization.

## System interface overview

![BFIM hardware interfaces](../docs/images/bfim-hardware-interfaces.svg)

## Proposed ESP32 GPIO allocation

Use this table as the current proposed allocation. It supersedes historical GPIO tables elsewhere in the repository.

| ESP32 GPIO | Function | Destination |
|---|---|---|
| GPIO18 | SPI SCK | W25Q32 CLK |
| GPIO19 | SPI MISO | W25Q32 DO |
| GPIO23 | SPI MOSI | W25Q32 DI |
| GPIO17 | SPI CS | W25Q32 /CS |
| GPIO21 | I²C SDA | SSD1306 SDA |
| GPIO22 | I²C SCL | SSD1306 SCL |
| GPIO13 | ISP MOSI | ATmega328P pin 17 |
| GPIO35 | ISP MISO | ATmega328P pin 18; input-only |
| GPIO14 | ISP SCK | ATmega328P pin 19 |
| GPIO4 | Reset interlock release request | Candidate control input to reviewed hardware circuit |
| GPIO25 | Power LED | LED + series resistor |
| GPIO26 | Verify LED | LED + series resistor |
| GPIO27 | Program LED | LED + series resistor |
| GPIO33 | Error LED | LED + series resistor |
| GPIO16 | Buzzer driver | NPN low-side driver; exact load to verify |
| GPIO32 | Verify button | Normally-open switch to GND; active-low |

GPIO12 is excluded. GPIO6–GPIO11 are reserved for module flash. GPIO34–GPIO39 are input-only; GPIO35 is used only as ISP MISO. Confirm the exact DevKit exposes the proposed pins and review boot-strapping states before finalizing.

## Hardware modules

### ESP32 DevKit V1 / ESP32-WROOM-32
- Receives host data over USB serial.
- Controls external flash, display, indicators and target ISP.
- Must not be relied on as the sole mechanism that establishes the target reset-safe state.

### W25Q32JV breakout
- Chip capacity: 32 Mbit / 4 MB; chip supply range 2.7–3.6 V.
- Proposed SPI signals: CS GPIO17, DO GPIO19, DI GPIO23, CLK GPIO18.
- Breakout VCC rating, header order, regulator, level shifting and pull-ups are unknown until the actual board is inspected.
- Follow [the inspection checklist](w25q32-breakout-inspection.md).

### ATmega328P-PU target
- Selected package: DIP-28; not yet purchased.
- Candidate supply/clock combination is 3.3 V and internal oscillator; final clock/fuses and ISP SCK must be confirmed together.
- VCC, AVCC, GND, RESET and ISP pin connections require review against the exact datasheet.
- A 32-KB image ceiling is provisional and depends on whether boot flash is reserved.

### OLED, LEDs, button and buzzer
- OLED supply and I²C pull-up voltage must be verified from the exact module.
- Each LED requires its own current-limiting resistor.
- Button input is proposed active-low on GPIO32.
- Buzzer is proposed as a low-side transistor-switched load on GPIO16; verify exact buzzer current, transistor pinout, base resistor and suppression requirements.

## Preliminary power domains

![BFIM power domains](../docs/images/bfim-power-domains.svg)

User-reported adapter: 5 V DC, 1 A, barrel connector. The user intends to cut the connector and solder male header pins. Do not infer wire polarity from colour. Measure polarity and output voltage with a multimeter; unplug from mains before cutting or soldering. Insulate each joint separately and label the wires.

- Do not apply 5 V to W25Q32 IC VCC or ESP32 GPIOs.
- Do not tie separate regulator outputs together.
- Do not power the DevKit from USB and external 5 V simultaneously unless the exact board power path is verified.
- The 5 V / 1 A adapter is for staged bring-up only, subject to measurements; it is not approved as the final all-load source.
- A separate 3.3 V peripheral rail is a candidate architecture, but regulator selection and current budget are not yet frozen.

## Reset interlock

Required default: ATmega RESET remains asserted during ESP32 power-off, reset, boot, crash and any fault. GPIO4 is only a proposed release request. A two-NPN clamp is documented as a candidate, not an approved circuit. Review transistor pinouts, base/emitter bias, power sequencing, leakage, RESET rise/fall and unpowered-domain behaviour. Consider a supervisor or dedicated logic if the discrete design cannot be proven safe.

## Required before wiring

- [ ] Inspect and record all actual component markings and module header labels.
- [ ] Measure adapter polarity and voltage; verify safe connector/terminal arrangement.
- [ ] Finalize power domains, regulator, protection and current budget.
- [ ] Finalize hardware-default reset interlock.
- [ ] Draw complete KiCad schematic and reconcile BOM quantities.
- [ ] Run KiCad ERC and independent schematic review.
- [ ] Verify all GPIO levels and target clock/ISP timing.
- [ ] Only then create a point-to-point wiring table and assembly procedure.

Do not wire from conceptual diagrams or stale tables.
