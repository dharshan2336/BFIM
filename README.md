# BFIM — Bootloader and Firmware Integrity Manager

BFIM is a firmware lifecycle project focused on validating an application image before selecting it for execution. The current Project 07 requirements define an STM32/CMSIS bootloader, implemented in modular Embedded C and verified through host-side tests and simulation.

**Project status:** STM32 architecture and hardware procurement baseline in progress. **NUCLEO-F411RE is the recommended board candidate, not yet confirmed as purchased or physically validated.** No STM32 target build or hardware validation is claimed.

## Project objectives

- Define and validate a bounded firmware image format.
- Reject malformed, truncated, out-of-range and corrupted images.
- Check image integrity using CRC and a cryptographic hash, keeping their roles distinct.
- Select an application only when its header, length and integrity checks pass.
- Handle interrupted updates without selecting an incomplete image.
- Verify boot decisions and update recovery through host tests and a simulated boot-flow.

## Core engineering scope

- Cortex-M vector table and reset hand-off.
- Flash memory layout and image metadata/header.
- CRC and hash calculation.
- Application validation and boot selection.
- Update-state handling and interrupted-update recovery.
- CMSIS-based target build and modular Embedded C.

## Verification requirements

The host test suite and boot-flow model will cover valid images, bad CRC, truncated images, invalid lengths, malformed headers, invalid application selection and interruption at each update stage.

Acceptance criteria:
1. Every malformed test image is rejected.
2. A valid image is accepted by the image validator.
3. An invalid or incomplete application is never selected in the test matrix.
4. An interrupted update recovers to a defined safe boot decision.
5. Test output records the input, expected result and observed result.

## Architecture and hardware status

The recommended board candidate is **STM32 NUCLEO-F411RE (STM32F411RE)**. The exact board purchase and hardware availability are not yet confirmed. The target-specific Flash layout, erase geometry, application offset, vector-table alignment, SRAM bounds and CMSIS device configuration must be derived from the exact selected MCU documentation; do not invent these values.

The proposed hardware list is documented in [hardware/bill-of-materials.md](hardware/bill-of-materials.md). The [hardware design notes](hardware/README.md) describe the current STM32 hardware direction and electrical review requirements.

The previous ESP32-WROOM-32 + ATmega328P + W25Q32 concept is retained as historical work only. It is not the current Project 07 target architecture. ATmega328P and ESP32 are excluded from the new STM32 target design. W25Q32 external SPI Flash is deferred until the selected STM32's internal Flash capacity and the update/staging strategy have been evaluated.

## Repository structure

| Path | Purpose |
|---|---|
| docs/ | Requirements, architecture, memory-layout decisions, test strategy and project records |
| hardware/ | Proposed STM32 BOM, hardware design notes and later schematics |
| firmware/ | STM32/CMSIS bootloader source and target configuration (implementation pending) |
| software/host/ | Host-side image parser, test-image generation and simulation tools |
| tests/ | Host tests, boot-flow and interrupted-update verification |
| .github/workflows/ | Automated host tests and, after target selection, CMSIS build checks |

## Engineering deliverables

- Requirements and measurable acceptance criteria.
- Architecture/block diagram and target-specific flash map.
- Modular Embedded C and CMSIS target build.
- Host image parser and malformed-image test suite.
- Simulated boot-flow and interrupted-update model.
- Hardware test procedure and UART/log evidence when hardware is available.
- README, CI workflow, test report and demo video.

## Current next steps

1. Confirm the exact STM32 board and verify its part marking/revision.
2. Inspect the board and verify ST-LINK/USB connection on the laptop.
3. Freeze the target flash geometry, bootloader region, application slots and vector-table relocation policy.
4. Implement the host image parser and malformed-image tests.
5. Build the boot-flow and power-interruption model.
6. Implement the portable Embedded C validation/state-machine modules.
7. Add the target-specific CMSIS startup, linker and build configuration.
8. Run local tests before publishing verified implementation changes.

## Historical implementation

The earlier ESP32/ATmega host utility and BFTR protocol are preserved for reference. They target a different architecture and must not be treated as the STM32 Project 07 image format or as evidence of STM32 functionality.

See [Project 07 STM32/CMSIS architecture](docs/stm32-cmsis-architecture.md), [requirements](docs/requirements.md), [development plan](docs/development-plan.md), [completion record](docs/completion-record.md) and [hardware BOM](hardware/bill-of-materials.md).
