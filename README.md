# BFIM: Bootloader and Firmware Integrity Manager

BFIM Project 07 is an STM32 firmware bootloader project. The bootloader checks an application image before allowing it to run. The current work covers the image format, integrity checks, vector-table validation, boot selection and recovery after an interrupted update.

**Project status:** The STM32 design and procurement notes are being prepared. NUCLEO-F411RE is the recommended board, but the board has not yet been confirmed as purchased or tested. No STM32 firmware build or hardware test is claimed.

## What the project will do

- Read and check a firmware image header.
- Reject truncated, malformed or out-of-range images.
- Check CRC and a cryptographic hash.
- Check the application vector table and reset-handler address.
- Start only an image that passes the required checks and has a valid update commit state.
- Ignore incomplete images after an interrupted update.
- Enter recovery mode if no valid application is available.

## Main engineering work

- STM32 Cortex-M bootloader using CMSIS.
- Modular Embedded C.
- Flash memory layout and image header.
- CRC and hash verification.
- Vector-table validation and application hand-off.
- Host-side tests and boot-flow simulation.
- CMSIS target build and hardware verification after the board is confirmed.

## Test requirements

The host tests and boot-flow model must cover valid images, bad CRC, bad hash, truncated images, invalid lengths, malformed headers, invalid vector tables and interrupted updates.

Acceptance criteria:

1. Every malformed image in the test matrix is rejected.
2. A valid image passes the image checks.
3. The boot model never selects an invalid or incomplete application.
4. An interrupted update cannot make a partial image bootable.
5. Test reports include the expected and observed result.

## Board and hardware

The current board candidate is **STM32 NUCLEO-F411RE (STM32F411RE)**. Confirm the exact board and MCU marking before setting Flash addresses, erase geometry, vector-table alignment, linker settings or CMSIS device configuration.

The proposed parts and quantities are listed in [hardware/bill-of-materials.md](hardware/bill-of-materials.md). The [hardware design baseline](hardware/hardware-design-baseline.md) records the current hardware plan. Pin assignments and the final Flash layout are still pending.

The previous ESP32-WROOM-32, ATmega328P and W25Q32 design is kept as historical reference. Its firmware, package format, transport protocol and diagrams are not part of the STM32 implementation. The W25Q32 may be reconsidered after the STM32 internal Flash capacity and update method have been reviewed.

## Repository layout

| Folder or file | Contents |
|---|---|
| `docs/` | Requirements, design decisions, architecture, development plan and test records |
| `docs/images/` | Diagrams from the previous ESP32/ATmega design, marked as legacy |
| `hardware/` | STM32 hardware notes and proposed bill of materials |
| `firmware/` | STM32 firmware plan; previous ESP32 sketch retained under `firmware/esp32/` |
| `software/host/` | Previous ATmega package builder and BFTR uploader, retained for reference |
| `tests/` | Project 07 test matrix and verification plan |
| `.github/workflows/` | CI for the previous ATmega host tests; STM32 tests are not yet connected |

## Development order

1. Confirm the exact STM32 board.
2. Check the MCU datasheet, reference manual and CMSIS device pack.
3. Define the image header and Flash layout.
4. Build the host parser and malformed-image tests locally.
5. Write the boot-flow and interrupted-update simulation.
6. Implement and test the portable Embedded C modules.
7. Add the CMSIS target build and hardware drivers.
8. Test on the board and record UART output.
9. Update the test report and record a demonstration.

The agreed workflow is to test changes locally before uploading the working implementation to GitHub.

## Current documentation

- [Project 07 requirements](docs/requirements.md)
- [STM32/CMSIS architecture](docs/stm32-cmsis-architecture.md)
- [Architecture decisions](docs/architecture-decisions.md)
- [Development plan](docs/development-plan.md)
- [Project progress record](docs/completion-record.md)
- [Hardware baseline](hardware/hardware-design-baseline.md)
- [Hardware bill of materials](hardware/bill-of-materials.md)
- [Verification plan](tests/README.md)
- [Test report template](docs/test-report-template.md)

## Legacy files

Files describing ESP32 GPIOs, ATmega ISP, W25Q32 staging, BFIM package v1 and BFTR framing are retained to preserve the earlier prototype work. They must not be used as specifications for the STM32 bootloader.
