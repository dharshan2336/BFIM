# BFIM Hardware Design Baseline — STM32 Project 07

**Revision:** 0.2 — STM32 hardware direction  
**Date:** 31 December 2026  
**Status:** Proposed baseline. NUCLEO-F411RE is the recommended development-board candidate; purchase and physical inspection are not yet confirmed. This document is not a wiring authorization or validated schematic.

## 1. Controller and target architecture

- **Recommended controller board:** STM32 NUCLEO-F411RE.
- **Target MCU on candidate board:** STM32F411RE (Cortex-M4).
- **Programming/debug interface:** onboard ST-LINK on the Nucleo board.
- **Primary storage direction:** STM32 internal Flash, subject to memory-map and update-strategy analysis.
- **Optional demonstration UI:** SSD1306 128×64 I²C OLED, status LEDs, push-button and active buzzer.
- **Host computer:** builds application firmware, generates test images, runs host-side tests and transfers update data through a defined interface.
- **Boot decision:** made by the STM32 bootloader. The laptop must not be the sole authority deciding whether an image is safe to execute.

The NUCLEO-F411RE is a candidate only. Confirm the exact board model, revision and MCU marking before freezing the linker script, memory map, pin assignments, clock setup, CMSIS device configuration or final BOM.

## 2. Current hardware BOM

The detailed component list and procurement cautions are maintained in [bill-of-materials.md](bill-of-materials.md).

| Component | Proposed quantity | Purpose | Status |
|---|---:|---|---|
| STM32 NUCLEO-F411RE | 1 | Main STM32 bootloader target and development board | Recommended candidate; confirmation pending |
| USB Mini-B data cable | 1 | ST-LINK connection, programming/debug and board power | Required; verify connector and cable |
| 830-point breadboard | 1 | Prototype optional external peripherals | Required if using external UI |
| Male-to-male jumper wires | 1 set | Breadboard wiring | Required if using external UI |
| Male-to-female jumper wires | 1 set | Board-to-module wiring | Required if needed by headers |
| SSD1306 128×64 I²C OLED | 1 | Display boot/update/validation status | Optional demonstration component |
| Red, green and yellow LEDs | 1 each | Error, ready and update status | Optional demonstration components |
| 330 Ω resistors | 3 | One current-limiting resistor per LED | Required if LEDs are fitted |
| 10 kΩ resistors | 2 | Provisional input bias/pull-up/pull-down allowance | Optional; final values depend on circuit |
| 6×6 mm tactile push button | 1 | User update/recovery request | Optional demonstration component |
| 100 nF capacitors | 3 | Local decoupling where required | Optional; quantity subject to schematic |
| 5 V active buzzer | 1 | Audible status/error indication | Optional; check exact current |
| 2N2222 NPN transistor | 1 | Candidate buzzer low-side driver | Only if required by buzzer load |
| 1 kΩ resistor | 1 | Candidate transistor base resistor | Validate against selected buzzer/transistor |
| Digital multimeter | 1 | Voltage, polarity, resistance and continuity checks | Required for safe bring-up; may be borrowed |

The OLED, LEDs, button and buzzer are not required for the core image parser, integrity checks or boot-selection policy. They are optional user-interface components for the physical demonstration.

## 3. Architecture and interface boundaries

### 3.1 Laptop / host side

Responsibilities:
- Build the application image using the selected STM32 toolchain.
- Generate valid and malformed test images.
- Run host-side image parser, validation and boot-policy tests.
- Transfer an update package to the STM32 using a documented transport protocol.
- Capture test output and development logs.

### 3.2 STM32 bootloader

Responsibilities:
- Start from reset using the target-specific startup and linker configuration.
- Read candidate image metadata from the configured storage region.
- Validate header format, declared length, address bounds and compatibility.
- Verify CRC and cryptographic hash.
- Validate vector-table stack pointer and reset-handler address.
- Check update commit state before application selection.
- Enter a defined recovery/fail-safe path when validation fails.
- Configure vector-table relocation and hand off to the application only after all checks pass.

### 3.3 Flash storage

The first design evaluation is based on the candidate MCU's internal Flash. The following must be confirmed from the exact device documentation and board revision:
- Flash origin and total capacity.
- Erase-sector/page geometry.
- Programming granularity and alignment.
- Bootloader-reserved region.
- Application region or regions.
- Any metadata/commit record location.
- SRAM bounds and vector-table alignment requirements.

Do not invent or copy Flash addresses from another STM32 family. Do not choose an A/B slot or staging layout until the selected MCU's memory capacity and erase geometry have been reviewed.

## 4. GPIO and peripheral allocation

**No GPIO allocation is frozen in this revision.** The STM32F411RE pinout, alternate-function mapping and board connector exposure must be checked against the exact NUCLEO-F411RE board documentation before wiring.

Candidate interface needs (pin numbers intentionally TBD):

| Peripheral | Interface | Signal requirements | Status |
|---|---|---|---|
| OLED | I²C | SDA, SCL, compatible supply and pull-up voltage | Optional; pins TBD |
| Status LEDs | GPIO outputs | One output per LED with individual series resistor | Optional; pins TBD |
| Push button | GPIO input | Defined pull-up/pull-down and debounce policy | Optional; pin TBD |
| Buzzer driver | GPIO output | Driver transistor if required by measured load | Optional; pin TBD |
| UART diagnostics | USART/UART | TX/RX pins and baud rate selected from board pinout | To be defined |
| ST-LINK | Onboard debug/programming interface | Use the board's documented ST-LINK USB connector | Board-integrated |

Do not reuse the ESP32 GPIO table from the previous design. ESP32 GPIO numbers have no direct mapping to STM32 pins.

## 5. Power architecture and electrical constraints

### Initial bring-up

- Begin with the Nucleo board's documented USB/ST-LINK power path.
- Do not connect an external supply until the exact board power-input rules and load budget have been checked.
- Do not connect two regulator outputs together.
- Do not back-feed USB from an external supply.
- Check the voltage requirements of each optional peripheral before connecting it.
- Confirm OLED I²C pull-up voltage is compatible with STM32 GPIO levels.
- Use an individual current-limiting resistor for each LED.
- Check the buzzer's exact voltage and current. Use a suitable transistor driver if the load exceeds safe GPIO drive capability.
- Verify the exact 2N2222 package pinout; pin order can vary by manufacturer and package.
- Place decoupling capacitors close to the relevant module supply pins and follow the selected regulator/module datasheets.

The previously mentioned 5 V / 1 A adapter is not approved as a final system supply. It is not needed for the first Nucleo USB bring-up. Any later external supply must be assessed against the board power path and measured total load.

## 6. External SPI Flash decision

**W25Q32 external SPI Flash is deferred and is not part of the current required purchase list.**

The previous ESP32/ATmega design used a W25Q32 32-Mbit (4 MB) SPI NOR breakout. That design is superseded. Before reconsidering external storage:
1. Confirm the exact STM32 board and MCU.
2. Calculate the bootloader, application and metadata storage requirements.
3. Review internal Flash capacity and erase geometry.
4. Define whether a staging area or redundant application slot is needed for safe interrupted-update recovery.
5. Only if internal Flash is insufficient, select an external flash part and compatible breakout.
6. Review voltage, SPI pin mapping, module header order, pull-ups, level shifting and write-protection behaviour from the exact module documentation.

Do not purchase or wire the old W25Q32 breakout merely because it appeared in the previous ESP32 design.

## 7. Superseded hardware

The following components belong to the previous architecture and are not part of the current STM32 target:

| Previous component | Current decision | Reason |
|---|---|---|
| ESP32 DevKit V1 / ESP32-WROOM-32 | Excluded from the target controller design | Project 07 requires an STM32/CMSIS bootloader |
| ATmega328P-PU DIP-28 | Excluded | It was the target of the previous ESP32-to-AVR programming concept |
| W25Q32 SPI NOR breakout | Deferred | External staging storage need has not been established |
| Separate ST-LINK programmer | Not required for NUCLEO-F411RE | Candidate board includes onboard ST-LINK |

Historical ESP32 GPIO tables, AVR ISP connections and reset-interlock circuits must not be used as wiring instructions for this STM32 design.

## 8. Hardware bring-up sequence

1. Obtain/confirm the exact STM32 board and record its model, revision and MCU marking.
2. Inspect the board, connectors and headers; verify the USB cable type.
3. Connect through the documented ST-LINK USB connector.
4. Confirm the ST-LINK interface is detected by the laptop and perform a basic board identification/programming check.
5. Verify board supply voltage and inspect for abnormal heating.
6. Develop and run host-side image parser tests before adding optional peripherals.
7. Add one optional peripheral at a time after confirming its voltage, current and pin requirements.
8. Verify UART diagnostic output after selecting a documented USART pin assignment.
9. Freeze the target Flash map, linker script, vector-table policy and update strategy from the exact MCU documentation.
10. Run hardware tests and capture UART/log evidence only after the firmware and test procedure are ready.

## 9. Blocking confirmations

- Confirm whether NUCLEO-F411RE is the board to be used or identify the actual selected STM32 board.
- Confirm the physical board revision and MCU marking.
- Confirm the board is available and the ST-LINK USB interface is detected.
- Confirm the exact SSD1306 module supply voltage and I²C pull-up arrangement if the OLED will be used.
- Confirm the exact buzzer model, voltage and current if the buzzer will be used.
- Decide whether optional LEDs, button and buzzer are required for the demonstration.
- Confirm the host-to-bootloader update transport before assigning UART pins or writing a transport-specific wiring table.

## 10. Engineering status

This document is a proposed hardware baseline only. No STM32 board purchase, assembly, wiring, Flash programming, UART hardware test or physical validation is claimed. No final pin map, schematic, power budget or target Flash address map has been approved.

The next hardware gate is to confirm the exact board and inspect it. The next software gate is host-side parser and boot-flow implementation, which can proceed before hardware is purchased.

## 11. References to repository documents

- [Detailed hardware BOM](bill-of-materials.md)
- [STM32/CMSIS architecture](../docs/stm32-cmsis-architecture.md)
- [Project requirements](../docs/requirements.md)
- [Development plan](../docs/development-plan.md)
- [Test matrix](../tests/README.md)
