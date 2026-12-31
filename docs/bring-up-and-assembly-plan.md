# Previous hardware assembly plan (legacy ESP32/ATmega design)

**Status:** Historical reference only. This plan does not apply to the current STM32 Project 07 hardware.

The steps below were written for the earlier ESP32 DevKit V1, ATmega328P-PU and W25Q32 design. Do not use them to wire the STM32 project.

## Historical scope

The old design used an ESP32 DevKit V1 as an update controller, an ATmega328P-PU as the target, and a W25Q32 SPI flash module for package staging. It also included an OLED, LEDs, a push-button and a buzzer.

The previous plan covered inspection of the ESP32, ATmega, W25Q32, OLED, buzzer, transistor and 5 V adapter. Its pin assignments, power domains, reset interlock and ISP sequence are specific to that design.

## Why this file is retained

The notes may be useful if the earlier prototype is revisited as a separate project. They are not part of the current Project 07 implementation plan.

For the current design, use:
- [STM32 hardware baseline](../hardware/hardware-design-baseline.md)
- [STM32 bill of materials](../hardware/bill-of-materials.md)
- [STM32/CMSIS architecture](stm32-cmsis-architecture.md)

No STM32 pin assignments or power connections are defined in this legacy document.
