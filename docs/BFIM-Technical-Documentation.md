# BFIM technical documentation: Project 07

**Revision:** 0.3  
**Date:** 31 December 2026  
**Status:** STM32 design notes. Firmware implementation and hardware testing have not started.

## 1. Project overview

BFIM is a firmware bootloader project. It checks an application image before the STM32 starts it. The current requirements call for an STM32 Cortex-M target, CMSIS and modular Embedded C.

NUCLEO-F411RE is the recommended development-board candidate. The exact board has not yet been confirmed. The linker script, Flash map, vector-table offset and device configuration must wait until the board and MCU marking are checked.

## 2. What the bootloader checks

- Image header and format version.
- Image length and memory bounds.
- CRC for accidental corruption.
- Cryptographic hash for image-content integrity.
- Vector-table alignment, initial stack pointer and reset-handler address.
- Update state, including whether the image has been fully written and committed.

CRC and a cryptographic hash serve different purposes. CRC detects common accidental data errors. A hash identifies the image contents, but does not prove who produced the firmware. If the project must authenticate the publisher, it will need a signature scheme and a defined trust-key provisioning process.

## 3. Boot sequence

1. The STM32 resets and starts the bootloader.
2. The bootloader reads the candidate image header.
3. It checks the header format, image length and address ranges.
4. It calculates and checks CRC and the selected hash.
5. It checks the application vector table and reset handler.
6. It checks that the update has reached its committed state.
7. It starts the application if every required check passes.
8. If no image passes, it enters the defined recovery state.

The exact Flash addresses, vector alignment, SRAM limits and hand-off sequence depend on the selected STM32 device.

## 4. Software structure

The image parser, bounds checks, CRC/hash routines, vector checks, boot policy and update-state logic should be separate from STM32-specific code.

The portable modules can be compiled and tested on the laptop. Flash access, UART, startup code, CMSIS device headers and vector-table hand-off belong in the STM32 target layer.

See [STM32/CMSIS architecture](stm32-cmsis-architecture.md) for the proposed module boundaries.

## 5. Image format and Flash layout

The image header has not been finalized. It must define:
- Magic value and format version.
- Header length and reserved fields.
- Target identifier or compatibility rule.
- Image length and application address policy.
- CRC algorithm and the bytes it covers.
- Hash algorithm and the bytes it covers.
- Update version and commit information.
- Byte order and exact package length.
- Signature fields and key identifier, if firmware authenticity is required.

The Flash layout depends on the selected MCU's capacity, erase geometry and programming rules. The bootloader region, application slot, metadata location and any staging area must be designed around those limits.

## 6. Interrupted updates

The bootloader must ignore an image that was only partly written. The update model will test interruptions during erase, programming, validation and commit.

After a reset, the bootloader may select only an image that passes all checks and has a valid committed state. The project still needs to decide whether the selected STM32 has enough internal Flash for the update method or whether external staging storage is needed.

## 7. Hardware and procurement

The current recommendation is NUCLEO-F411RE. It has onboard ST-LINK, so a separate programmer is not needed for that board. Confirm the exact board and connector before purchasing a USB cable.

The proposed parts and quantities are listed in [hardware/bill-of-materials.md](../hardware/bill-of-materials.md). The [hardware design baseline](../hardware/hardware-design-baseline.md) records the current plan. No pin map or schematic has been approved.

The ATmega328P and ESP32 belong to the earlier design and are excluded from the current target. The W25Q32 external SPI Flash is deferred until the internal Flash layout and update method have been reviewed.

## 8. Project status

| Item | Status |
|---|---|
| Requirements and acceptance criteria | Draft updated |
| STM32/CMSIS architecture | Proposed |
| Board | NUCLEO-F411RE recommended; confirmation pending |
| Image format | Not finalized |
| Host parser and malformed-image tests | Not implemented |
| Boot-flow simulation | Not implemented |
| Interrupted-update model | Not implemented |
| Portable Embedded C modules | Not implemented |
| CMSIS target build | Waiting for target confirmation |
| Hardware and UART evidence | Not available |

Do not describe planned modules or simulations as completed. Record test results only after running the relevant tests and saving their output.
