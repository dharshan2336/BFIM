# Hardware Design Notes

**Status:** Preliminary proposal; not a validated schematic.

## Proposed GPIO map

| ESP32 GPIO | Use |
|---|---|
| 18 | W25Q32 SCK |
| 19 | W25Q32 MISO |
| 23 | W25Q32 MOSI |
| 5 | W25Q32 CS |
| 21 | OLED SDA |
| 22 | OLED SCL |
| 13 | ATmega ISP MOSI |
| 35 | ATmega ISP MISO (input-only pin) |
| 14 | ATmega ISP SCK |
| 4 | Target reset-control signal |
| 25 | Power LED |
| 26 | Verify LED |
| 33 | Program LED |
| 27 | Error LED |
| 12 | 2N2222 buzzer driver |
| 32 | Verify push button (active-low) |

## Wiring checklist

- W25Q32: /CS to GPIO5 with pull-up; DO to GPIO19; /WP and /HOLD pulled up to 3.3 V; GND common; DI to GPIO23; CLK to GPIO18; VCC 3.3 V with local 100 nF decoupling.
- ATmega328P: RESET on pin 1 with a 10 kΩ pull-up to 3.3 V and a reviewed reset driver; VCC pin 7 and AVCC pin 20 to 3.3 V; GND pins 8 and 22 to common GND; ISP MOSI pin 17, MISO pin 18 and SCK pin 19 to assigned ESP32 GPIOs.
- OLED: 3.3 V, GND, SDA GPIO21, SCL GPIO22; check module voltage compatibility.
- LEDs: one 330 Ω series resistor per LED.
- Buzzer: 5 V low-side 2N2222 switch; 1 kΩ base resistor; verify transistor pinout.
- Button: GPIO32 to normally-open switch to GND, using internal pull-up or documented external pull-up.

## Critical electrical checks

1. Do not apply 5 V to W25Q32 or ATmega VCC/AVCC.
2. Ensure all logic grounds are common.
3. Confirm the 3.3 V regulator can handle ESP32 current transients.
4. Target RESET must default to asserted during ESP32 power-up, reset and power loss.
5. Check ESP32 bootstrapping constraints for all selected GPIOs.
6. Confirm ATmega fuse / clock settings before choosing ISP programming speed.
7. Confirm all package pin numbers against exact datasheets.

## Schematic completion tasks

- [ ] Draw complete electrical schematic with component reference designators.
- [ ] Add exact reset-driver topology and fail-safe default behavior.
- [ ] Add supply regulation, decoupling and protection.
- [ ] Reconcile exact resistor and capacitor quantities.
- [ ] Run ERC in KiCad.
- [ ] Review against component datasheets before assembly.
