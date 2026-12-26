# Firmware — STM32/CMSIS Bootloader

**Status:** Architecture and requirements baseline only. No STM32 target build or hardware test is claimed.

## Firmware responsibilities

The bootloader is responsible for:

- Establishing a safe reset/startup state.
- Locating and parsing the configured application image header.
- Checking image bounds and target flash-region constraints.
- Verifying CRC and the selected cryptographic hash.
- Validating the application vector table and entry point.
- Applying the boot-selection and update-commit policy.
- Entering the valid application or the defined recovery/fail-safe state.
- Reporting boot and validation decisions over the configured UART.

## Software boundaries

Keep the decision logic portable and host-testable. Separate the implementation into interfaces for:

- Image header parsing and bounds checks.
- CRC and hash calculation.
- Application/vector-table validation.
- Boot selection and update state.
- Flash read/program/erase.
- UART diagnostics.
- CMSIS device startup and vector-table hand-off.

The portable modules must not depend directly on STM32 peripheral registers. Device-specific operations belong in a target layer selected for the exact STM32 part.

## CMSIS target configuration

The following are intentionally TBD until the MCU/board is selected:

- CMSIS device header and device pack version.
- Startup assembly/C file and linker script.
- Flash base, size, erase geometry and programming granularity.
- Bootloader and application slot addresses.
- Vector-table offset/alignment and VTOR configuration.
- SRAM bounds and stack pointer validation.
- UART instance, clock tree and debug interface.

Do not copy addresses or sector sizes from a different STM32 family.

## Update safety

A partially written image must never become bootable. The update model must distinguish image data being written from an image that has passed validation and has been committed. The exact A/B, staging or recovery layout depends on the selected device's flash geometry.

If no valid application exists, enter the documented recovery/fail-safe state. Do not branch to an application based only on a magic value or a header flag.

## Legacy firmware

The earlier firmware/esp32/bfim_esp32.ino file belongs to the superseded ESP32-to-ATmega prototype. It is retained for reference and is not the STM32 implementation.
