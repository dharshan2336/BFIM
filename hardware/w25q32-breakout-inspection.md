# W25Q32JV Breakout Module Inspection and Wiring Checklist

**Status:** Pending physical module inspection. Do not wire VCC until the module input-voltage design is identified.

## Confirmed chip-level facts

The W25Q32JV flash IC is a 32-Mbit (4-MB) SPI NOR device. The IC supply range is 2.7–3.6 V. Its common 8-pin package signals are:

| IC pin | Signal |
|---:|---|
| 1 | /CS |
| 2 | DO / IO1 |
| 3 | /WP / IO2 |
| 4 | GND |
| 5 | DI / IO0 |
| 6 | CLK |
| 7 | /HOLD or /RESET / IO3 |
| 8 | VCC |

Reference: Winbond W25Q32JV datasheet, package pin assignment and electrical characteristics: https://www.mouser.com/datasheet/2/949/w25q32jv_revg_03272018_plus-1489806.pdf

## Why breakout identification matters

Breakout boards are not standardized. Depending on the board, it may include:
- Only the flash IC and decoupling capacitor.
- Pull-up resistors on /CS, /WP and /HOLD.
- A 3.3-V regulator on the module input.
- Logic-level translation.
- Different header pin order or extra pins.

A board with a regulator does not automatically include logic-level translation. A board with level shifters does not automatically mean its supply pin is 5-V tolerant. Confirm the exact circuit or manufacturer specification.

## Inspection checklist

- [ ] Photograph the top side so every header label is readable.
- [ ] Photograph the underside and component markings.
- [ ] Record all header labels in their physical order.
- [ ] Record the flash IC top marking.
- [ ] Identify any regulator IC and its marking.
- [ ] Identify any level-shifter IC or resistor-divider network.
- [ ] Identify pull-up resistors on /CS, /WP and /HOLD.
- [ ] Check whether the seller/manufacturer specifies 3.3-V-only or 5-V-capable VCC input.
- [ ] Confirm the module ground and supply pins before powering.

## Provisional ESP32 signal mapping

Only map these after the breakout's silkscreen labels have been confirmed:

| Module signal label | ESP32 DevKit V1 |
|---|---|
| CS / SS | GPIO17 |
| DO / SO / MISO | GPIO19 |
| DI / SI / MOSI | GPIO23 |
| CLK / SCK | GPIO18 |
| GND | GND |
| VCC | Pending module voltage identification |

Do not infer pin order from a different seller's board photograph.

## First power-on procedure

1. Keep the module disconnected from ESP32 GPIOs.
2. Identify the module's supply input from its documentation and markings.
3. Use a current-limited bench supply at the verified voltage.
4. Measure the module rail at the flash IC VCC pin.
5. Check for unexpected heating or excessive current.
6. Power down before connecting SPI lines.
7. Connect common ground and SPI signals.
8. Start at a conservative SPI clock and read the JEDEC ID.
9. Perform a small erase/write/read-back test only after the ID and voltage are correct.

## Required evidence before schematic freeze

Attach the user's actual top/bottom module photos, header pin order, regulator/level-shifter identification, and measured flash supply voltage. The exact breakout symbol/connector pin mapping must be derived from this evidence, not from a generic module image.
