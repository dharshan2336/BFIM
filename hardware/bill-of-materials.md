# BFIM Project 07 — STM32 Hardware Bill of Materials

**Revision:** 0.1  
**Status:** Proposed procurement list; not a frozen schematic BOM  
**Target candidate:** STM32 NUCLEO-F411RE  
**Architecture:** STM32/CMSIS bootloader with host-side firmware preparation and testing

> The NUCLEO-F411RE is the current recommended candidate, not yet confirmed as purchased or physically available. Confirm the exact board and revision before freezing pin assignments, power design, linker configuration or the final BOM. This list includes the optional display and indicators requested for the prototype demonstration.

## 1. Main hardware

| No. | Component | Specification / description | Quantity | Role | Status |
|---:|---|---|---:|---|---|
| 1 | STM32 development board | NUCLEO-F411RE, STM32F411RE | 1 | Runs the bootloader and application; onboard ST-LINK is used for programming/debugging | Required; board selection pending |
| 2 | USB data cable | USB Mini-B data cable compatible with the board's ST-LINK USB connector | 1 | Laptop connection, board power, programming and debug | Required |
| 3 | Solderless breadboard | 830-point | 1 | Prototype peripheral wiring | Required for external components |
| 4 | Jumper wires | Male-to-male | 1 set | Breadboard connections | Required |
| 5 | Jumper wires | Male-to-female | 1 set | Board-to-peripheral connections, where needed | Required |

## 2. Display and status indicators

| No. | Component | Specification / description | Quantity | Role | Status |
|---:|---|---|---:|---|---|
| 6 | OLED display | SSD1306, 128×64, I²C | 1 | Displays boot, validation, update and recovery status | Optional demonstration interface; included |
| 7 | Red LED | 5 mm | 1 | Invalid image / error indication | Optional; included |
| 8 | Green LED | 5 mm | 1 | Valid image / application-ready indication | Optional; included |
| 9 | Yellow LED | 5 mm | 1 | Update-in-progress indication | Optional; included |
| 10 | LED resistor | 330 Ω, suitable power rating | 3 | One current-limiting resistor per LED | Required if external LEDs are fitted |

## 3. Control and supporting components

| No. | Component | Specification / description | Quantity | Role | Status |
|---:|---|---|---:|---|---|
| 11 | Resistor | 10 kΩ | 2 | Optional pull-up/pull-down or input biasing, as defined by the final circuit | Optional; included |
| 12 | Push button | 6×6 mm tactile, normally open | 1 | Manual update/recovery request or user input | Optional; included |
| 13 | Ceramic capacitor | 100 nF | 3 | Local decoupling for external modules and logic circuits where required | Optional; included |
| 14 | Active buzzer | 5 V, exact current rating to be checked | 1 | Audible success/error indication | Optional; included |
| 15 | NPN transistor | 2N2222; verify exact package pinout | 1 | Low-side driver for the buzzer if its load exceeds GPIO drive capability | Required if the selected buzzer needs this driver |
| 16 | Resistor | 1 kΩ | 1 | Candidate transistor base resistor; verify against buzzer current and transistor drive requirements | Required if using the transistor driver |

## 4. Test equipment

| No. | Component | Specification / description | Quantity | Role | Status |
|---:|---|---|---:|---|---|
| 17 | Digital multimeter | DC voltage, resistance and continuity measurement | 1 | Checks supply voltage, polarity, continuity and prototype faults | Required for safe hardware bring-up; borrow if already available |

## 5. Items deliberately excluded or deferred

| Component | Decision | Reason |
|---|---|---|
| ESP32 DevKit V1 | Excluded from the new target architecture | STM32 is the required main controller for Project 07 |
| ATmega328P-PU | Excluded | The revised project is an STM32 bootloader and STM32 application target, not an ESP32-to-AVR programming gateway |
| W25Q32 SPI Flash breakout | Deferred | First inspect the selected STM32's internal Flash capacity and erase geometry and decide whether the update design needs external staging storage |
| Separate ST-LINK programmer | Not required for NUCLEO-F411RE | The Nucleo board includes an onboard ST-LINK debugger/programmer |
| Separate 5 V supply | Not required for initial Nucleo bring-up | Begin with the board's approved USB power path; add external power only after a load and power-budget review |

## 6. Electrical and procurement cautions

1. **Board confirmation:** Verify the exact board is NUCLEO-F411RE and check the board revision and connector type before purchasing the cable.
2. **OLED:** Confirm that the specific SSD1306 module accepts the intended supply voltage and that its I²C pull-ups do not expose STM32 pins to an incompatible voltage.
3. **Buzzer:** Confirm the exact buzzer current and whether it is an electromagnetic/inductive load. Select the transistor drive and any suppression component from the buzzer datasheet and reviewed schematic; do not assume all active buzzers are electrically identical.
4. **Transistor:** 2N2222 package pinouts vary by manufacturer and package. Check the exact datasheet before wiring.
5. **LEDs:** Use one series resistor per LED. Confirm LED polarity and calculate resistor value from the selected LED forward voltage and desired current.
6. **Capacitors:** Place decoupling capacitors close to the relevant module supply pins. The listed quantity is provisional and may increase after schematic review.
7. **Resistors:** The two 10 kΩ resistors are a provisional allowance, not a finalized pull-up/pull-down count. Confirm every bias requirement in the schematic.
8. **Power:** Do not connect external supply rails to the Nucleo until its board power-input rules and the complete circuit power budget are reviewed. Avoid connecting two regulator outputs together.
9. **No wiring from this BOM alone:** This list is for procurement planning. It is not a schematic, pin map or authorization to connect the components.

## 7. Bring-up sequence

1. Inspect the board and confirm the exact MCU marking and board revision.
2. Connect the Nucleo to the laptop using a known-good USB data cable.
3. Verify ST-LINK detection and perform a basic board/programming check.
4. Develop and run host-side parser and malformed-image tests on the laptop.
5. Add external OLED, LEDs, button and buzzer one subsystem at a time after checking their electrical ratings.
6. Freeze the target Flash layout, bootloader/application regions, vector-table policy and update strategy from the exact STM32 documentation.
7. Only then finalize the circuit schematic, quantities, pin map and hardware test procedure.

## 8. Procurement status

All quantities above are proposed planning quantities. They are not evidence that the components are owned, purchased, assembled or tested. Update this section with actual procurement status and part markings after the user checks the physical components.

**Current target decision:** NUCLEO-F411RE recommended; final confirmation pending.  
**Hardware validation:** Not yet performed for this STM32 architecture.
