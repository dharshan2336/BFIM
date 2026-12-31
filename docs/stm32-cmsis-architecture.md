# STM32/CMSIS Architecture — Project 07

**Revision:** 0.2  
**Date:** 31 December 2026  
**Status:** Proposed software architecture; NUCLEO-F411RE recommended candidate, exact target confirmation pending

## 1. Purpose

This document defines the software boundaries for the Project 07 STM32 bootloader. The recommended development-board candidate is NUCLEO-F411RE (STM32F411RE), but the board has not yet been confirmed as purchased or physically validated. Target-specific values must be frozen only after checking the exact MCU ordering code, board revision and official device documentation.

## 2. High-level flow

```mermaid
flowchart TD
    A[Reset] --> B[Bootloader startup]
    B --> C[Read candidate image metadata]
    C --> D[Validate header and bounds]
    D -->|Invalid| R[Recovery / fail-safe]
    D -->|Valid structure| E[Check CRC and hash]
    E -->|Failure| R
    E -->|Pass| F[Validate vector table and entry point]
    F -->|Invalid| R
    F -->|Valid| G[Check committed update state]
    G -->|Not committed| R
    G -->|Committed| H[Select application]
    H --> I[Set vector table and hand off]
```

The diagram describes the intended decision flow, not implemented behaviour or hardware evidence.

## 3. Software layers

| Layer | Responsibility | Host-testable |
|---|---|---|
| Image format | Header fields, version, byte order and signed/hashed regions | Yes |
| Image parser | Decode fields and reject malformed/truncated buffers | Yes |
| Bounds validation | Check lengths, offsets and configured memory regions | Yes |
| Integrity | CRC and cryptographic hash | Yes |
| Vector validation | Check stack pointer, reset handler and alignment against target configuration | Yes, with fixtures |
| Boot policy | Decide which validated/committed image may run | Yes |
| Update model | Represent write, verify, commit and interruption states | Yes |
| Flash backend | Read, erase and program selected STM32 flash | Hardware/target dependent |
| CMSIS platform | Device headers, startup, vector table, clocks and hand-off | Target dependent |
| Diagnostics | UART messages and result codes | Partly |

The parser and policy layers should consume byte buffers and explicit configuration structures. They should not read STM32 registers directly.

## 4. Image format — fields to freeze

A versioned image header is required. Before implementation is treated as stable, specify:

- Magic and format version.
- Header length and any reserved fields.
- Target/device identifier or compatible target range.
- Image length and load/application address policy.
- Image CRC algorithm, parameters and covered byte range.
- Cryptographic hash algorithm and covered byte range.
- Optional signature algorithm, key identifier and signature encoding if publisher authentication is in scope.
- Update generation/version and commit semantics.
- Byte order and exact total package-length rule.

CRC detects accidental corruption. A cryptographic hash identifies image contents but does not, by itself, prove who produced the image. If authenticity is required, add a digital signature and define the trust anchor and provisioning process.

## 5. Boot selection rules

An image is eligible for selection only when all of the following are true:

1. The full header is present and supported.
2. The declared image range is within the supplied data and the configured application region.
3. CRC and hash checks pass.
4. The vector table satisfies the selected STM32's alignment and SRAM/flash constraints.
5. The reset handler points into the permitted application region and has the required instruction-set state bit.
6. The image is marked committed according to the update protocol.
7. Any configured version or compatibility policy passes.

If no candidate meets these conditions, the bootloader must enter a defined recovery/fail-safe path. It must not jump to an invalid application.

The exact vector-table alignment, SRAM range, flash range and VTOR behaviour must come from the selected device's documentation.

## 6. Interrupted-update model

The update model shall distinguish at least these stages:

1. Update requested.
2. Destination prepared/erased.
3. Image bytes written.
4. Image structure and integrity verified.
5. Commit metadata written.
6. Boot selection after reset.

Inject a simulated interruption before and after each state transition, including during erase, during image write, during validation and while writing commit metadata. A candidate must not become bootable until the complete image is validated and the commit rule is satisfied.

Whether the target uses A/B slots, a staging area or another scheme depends on the actual flash geometry and available capacity. Do not select a layout before confirming the MCU and memory map.

## 7. Target configuration required

The following values must be recorded in a target-specific configuration and checked against the STM32 datasheet/reference manual:

- Exact MCU ordering code and board revision.
- Flash origin, size, erase unit and programming granularity.
- Bootloader region and application region(s).
- SRAM origin and size.
- Vector-table alignment and VTOR support.
- Clock/startup configuration.
- CMSIS device pack and version.
- Startup file, linker script and compiler version.
- UART instance and pin assignment.
- Debug/programming interface.

## 8. Suggested source layout

The following layout is a proposed organisation, not a claim that these modules already exist:

- firmware/common/image_header.c and image_header.h
- firmware/common/image_validate.c and image_validate.h
- firmware/common/crc.c and crc.h
- firmware/common/hash_port.h
- firmware/common/boot_policy.c and boot_policy.h
- firmware/common/update_state.c and update_state.h
- firmware/platform/stm32/flash_port.c and flash_port.h
- firmware/platform/stm32/boot_handoff.c and boot_handoff.h
- firmware/platform/stm32/uart_log.c and uart_log.h
- software/host/ for image fixtures, parser and simulation
- tests/ for host unit, state-machine and fault-injection tests

## 9. Hardware and procurement baseline

The recommended board candidate is **NUCLEO-F411RE (STM32F411RE)**. It includes an onboard ST-LINK programming/debug interface; a separate ST-LINK is not required for this board. A compatible USB Mini-B data cable is required for the ST-LINK USB connector.

The proposed component quantities, functions, optional demonstration peripherals and electrical cautions are maintained in [hardware/bill-of-materials.md](../hardware/bill-of-materials.md). The [hardware design notes](../hardware/README.md) are the current STM32 hardware overview.

The proposed BOM includes the board, USB data cable, breadboard, jumper wires, SSD1306 OLED, red/green/yellow LEDs with individual 330 Ω resistors, two 10 kΩ resistors, tactile push button, three 100 nF capacitors, 5 V active buzzer, 2N2222 transistor, 1 kΩ base resistor and a digital multimeter.

The display, LEDs, button and buzzer are optional user-interface/demo components; the bootloader's core image validation does not depend on them. The resistor/capacitor quantities are provisional and must be reconciled against the final schematic.

The ATmega328P-PU and ESP32 belong to the superseded architecture and are excluded. The W25Q32 external SPI Flash breakout is deferred until the selected STM32's internal Flash capacity, erase geometry and update/staging strategy have been evaluated. Do not purchase it based only on the previous design.

## 10. Evidence status

This remains an architecture and procurement proposal. No STM32 target build, physical board bring-up, peripheral wiring, flash programming, UART hardware test or hardware validation is claimed. The host parser, simulation, portable C modules and CMSIS target build must be reported separately with actual commands and results as they are implemented.

## 11. Next engineering gates

1. Confirm and obtain the exact NUCLEO-F411RE board (or record a different selected board).
2. Verify the board and ST-LINK USB connection on the laptop.
3. Read the exact MCU datasheet/reference manual and freeze target memory parameters.
4. Define the Flash update strategy and decide whether external staging memory is needed.
5. Complete host-side parser and malformed-image tests.
6. Implement portable C validation and boot-policy modules.
7. Add CMSIS target startup, linker and build configuration.
8. Review the circuit schematic and validate the external demonstration peripherals before wiring.
