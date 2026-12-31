# Engineering diagrams

The SVG files in this folder were drawn for the earlier ESP32-to-ATmega prototype. They do not describe the current STM32 Project 07 design.

| File | Original subject | Current status |
|---|---|---|
| `bfim-system-architecture.svg` | ESP32, W25Q32, ATmega and host | Legacy |
| `bfim-update-sequence.svg` | ESP32 package reception and AVR programming | Legacy |
| `bfim-hardware-interfaces.svg` | ESP32 GPIO and AVR ISP wiring | Legacy |
| `bfim-power-domains.svg` | Previous ESP32/AVR power arrangement | Legacy |

These drawings are kept as records of the earlier design. Do not use them to build or wire the STM32 project.

The current STM32 hardware and software descriptions are in:
- [STM32 hardware baseline](../../hardware/hardware-design-baseline.md)
- [STM32 bill of materials](../../hardware/bill-of-materials.md)
- [STM32/CMSIS architecture](../stm32-cmsis-architecture.md)

A replacement diagram should be added after the board, Flash layout and update transport have been confirmed. The existing SVGs are conceptual drawings, not electrical schematics or test evidence.
