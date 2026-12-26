# BFIM Technical Documentation — Project 07

**Revision:** 0.2  
**Date:** 26 December 2026  
**Status:** STM32/CMSIS architecture baseline; implementation and hardware validation pending

## 1. Project overview

BFIM is a firmware lifecycle project. Its bootloader validates an application image and selects it for execution only after the image structure, length, integrity and boot policy checks succeed. The active Project 07 engineering focus is STM32/CMSIS and modular Embedded C.

## 2. Core engineering areas

- Cortex-M vector table and application hand-off.
- Flash memory layout and image header.
- CRC for accidental-corruption detection.
- Cryptographic hash for image integrity.
- Boot selection and recovery behaviour.
- Safe handling of interrupted updates.

CRC and hash are not interchangeable. CRC detects common accidental corruption. A cryptographic hash identifies image contents but does not prove the image came from an authorized publisher. If publisher authentication is required, a signature scheme and trusted key provisioning must be specified separately.

## 3. Intended boot sequence

1. Reset and bootloader startup.
2. Locate candidate image metadata.
3. Validate header format and all lengths/offsets.
4. Confirm the image fits the configured application region.
5. Calculate and compare CRC and cryptographic hash.
6. Validate vector-table alignment, initial stack pointer and reset handler.
7. Check that the candidate has been fully written and committed.
8. Select and hand off to the valid application.
9. If no candidate passes, enter the defined recovery/fail-safe state.

The exact memory addresses, vector alignment, SRAM bounds and hand-off sequence depend on the selected STM32 device and must not be guessed.

## 4. Software architecture

The implementation will separate portable image parsing, bounds checks, CRC/hash, vector validation, boot policy and update-state logic from STM32-specific flash, UART, startup and CMSIS operations. This allows the core logic to be compiled and tested on the host before hardware is available.

See [STM32/CMSIS architecture](stm32-cmsis-architecture.md) for the proposed module boundaries and interrupted-update model.

## 5. Image format and flash layout

The image header is not yet frozen. It must define magic, format version, header size, target compatibility, image length, CRC parameters and covered range, hash algorithm and covered range, and update commit/version semantics. If signatures are included, the signed bytes, algorithm, key identifier and signature encoding must be defined.

The exact flash layout depends on the STM32 part's flash origin, capacity, erase geometry, programming granularity and whether multiple image slots are feasible. The linker script and CMSIS device configuration remain pending target selection.

## 6. Interrupted-update safety

A partially written image must never be selected. The update model will inject interruption during erase, programming, validation and commit. After restart, the bootloader may select only a fully validated committed image; otherwise it enters the recovery/fail-safe state.

## 7. Target selection and procurement

The exact STM32 MCU/board has not yet been recorded as selected. Device-specific implementation and physical validation remain blocked until the target is confirmed.

The previously discussed ATmega328P-PU and W25Q32 breakout have not been purchased. Those parts belonged to the superseded ESP32-to-ATmega concept and are not prerequisites for the current host-side STM32 work.

## 8. Current status

- Requirements and acceptance criteria: updated draft.
- STM32/CMSIS architecture: proposed.
- Host image parser and malformed-image tests: not yet implemented.
- Boot-flow and interrupted-update simulation: not yet implemented.
- Portable Embedded C core: not yet implemented.
- CMSIS target build: blocked on exact target selection.
- Hardware and UART evidence: not available.

Do not represent planned modules or simulation as completed functionality. Update this document only when implementation and test evidence are available.
