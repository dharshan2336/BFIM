# Hardware Design Notes — STM32 Project 07

**Status:** Proposed STM32 hardware baseline. No STM32 circuit has been assembled or electrically validated yet.

## Current target candidate

The recommended development board is **NUCLEO-F411RE (STM32F411RE)**. This is a candidate, not a confirmed purchase or frozen target. Confirm the exact board and revision before assigning pins or creating a target linker/Flash configuration.

The NUCLEO-F411RE includes an onboard ST-LINK programming/debug interface. A separate ST-LINK programmer is therefore not part of the proposed purchase list. Use a compatible USB Mini-B data cable for the ST-LINK USB connector.

## Hardware bill of materials

See the detailed [STM32 hardware bill of materials](bill-of-materials.md) for the complete table, quantities, purposes, optional demonstration components, exclusions and electrical cautions.

The proposed BOM includes:
- NUCLEO-F411RE and USB data cable.
- Breadboard and jumper-wire sets.
- SSD1306 I²C OLED.
- Red, green and yellow status LEDs with individual 330 Ω resistors.
- Push button and provisional 10 kΩ bias resistors.
- 100 nF decoupling capacitors.
- 5 V active buzzer with a candidate 2N2222 low-side driver and 1 kΩ base resistor.
- Digital multimeter for safe bring-up.

The OLED, LEDs, button and buzzer are demonstration/interface options. The core bootloader and image validation do not depend on these user-interface components.

## Architecture boundaries

- **Laptop:** builds application firmware, prepares test images, runs host parser tests and transfers an update package through a defined interface.
- **STM32:** executes the bootloader, reads the candidate image from its configured storage, validates the image and vector table, enforces update commit rules, and decides whether to launch the application or enter recovery.
- **Internal Flash:** expected to hold the bootloader and application image in the initial design, subject to the exact MCU memory map and update strategy.
- **External SPI Flash:** not included in the current purchase list. Reconsider only if the chosen update strategy and internal Flash capacity require staging storage.

The laptop must not be the only component making the final boot decision. The STM32 bootloader must independently validate the image at startup.

## Items excluded from the STM32 target architecture

- ESP32 DevKit V1 — previous architecture.
- ATmega328P-PU — previous target MCU.
- W25Q32 SPI Flash breakout — deferred pending Flash-layout and staging-storage analysis.
- Separate ST-LINK — unnecessary with the proposed NUCLEO-F411RE.

## Electrical review requirements

Before wiring:
1. Confirm the exact board revision and all connector/pin labels.
2. Verify OLED supply voltage and I²C pull-up levels.
3. Check buzzer current and select the driver from its datasheet.
4. Check the exact 2N2222 package pinout.
5. Calculate LED resistor values and verify the current budget.
6. Finalize decoupling placement and supply topology.
7. Draw and review a complete schematic before making connections.

Do not treat the BOM as a validated schematic or pinout. The exact STM32 Flash geometry, erase units, application offset, vector-table alignment, SRAM bounds and CMSIS device configuration must be obtained from the confirmed MCU's documentation.
