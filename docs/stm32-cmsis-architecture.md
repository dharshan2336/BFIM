# STM32/CMSIS Architecture — Project 07

**Revision:** 0.1  
**Date:** 26 December 2026  
**Status:** Proposed software architecture; target-specific details remain open

## 1. Purpose

This document defines the software boundaries for the Project 07 STM32 bootloader. It is deliberately independent of a specific STM32 part until the exact MCU and board are confirmed.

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

Whether the target uses A/B slots, a staging area or another scheme depends on the actual flash geometry and available capacity. Do not select a layout before choosing the MCU.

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

## 9. Hardware procurement note

The ATmega328P-PU and W25Q32 breakout belong to the previous ESP32-to-ATmega concept. The user has not purchased them. They are not required for host-side STM32 image parsing or boot-flow simulation.

The STM32 MCU/board has not yet been identified. CMSIS target integration and physical tests remain blocked until the exact target is selected and available.

## 10. Evidence status

At this revision, this is an architecture proposal only. The host parser, simulation, portable C modules and CMSIS target build are not yet implemented under the STM32 Project 07 architecture. Record actual test commands, results and commit identifiers as those modules are developed.
