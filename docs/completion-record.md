# BFIM project progress record

**Record date:** 31 December 2026  
**Repository:** https://github.com/dharshan2336/BFIM  
**Status:** Requirements and design documentation updated. STM32 software and hardware testing have not started.

## Current direction

Project 07 calls for an STM32/CMSIS bootloader written in modular Embedded C. It must check firmware images, verify CRC and hash, validate the application vector table, make a safe boot decision and handle interrupted updates.

NUCLEO-F411RE is the recommended board candidate. The exact board has not been confirmed as purchased or available. No STM32 memory addresses, Flash erase geometry, vector offset, CMSIS device header or linker settings have been approved.

## Previous design

The ESP32-WROOM-32, ATmega328P and W25Q32 design belongs to the earlier prototype. Its code, package format, transport protocol and diagrams remain in the repository for reference. They are not the implementation of Project 07.

The ATmega328P-PU and W25Q32 breakout were not purchased for that earlier design. Neither is required to begin the current host-side work.

## Documentation status

The repository now contains:
- Project 07 requirements and acceptance criteria.
- STM32/CMSIS architecture notes.
- Architecture decision records.
- A development plan and test matrix.
- A proposed STM32 hardware BOM.
- STM32 hardware design notes.
- A progress record and test report template.
- Legacy notes for the previous ESP32/ATmega design.

## Work status

| Workstream | Status | Evidence still needed |
|---|---|---|
| Project 07 requirements | Draft updated | Review and approval |
| STM32 board selection | Open | Exact board and MCU marking |
| Image format | Not frozen | Header, CRC/hash coverage and commit rules |
| Host image parser | Not started | Source code, fixtures and test results |
| Boot-flow simulation | Not started | State model and test results |
| Interrupted-update model | Not started | Fault injection at each update stage |
| Portable Embedded C | Not started | Host build and unit-test output |
| CMSIS target build | Waiting | Confirmed target, device pack and linker setup |
| Hardware validation | Waiting | Board, wiring review and test results |
| UART evidence and demo | Not started | Working target and recorded output |

## Acceptance criteria

1. Every malformed image in the test matrix is rejected.
2. A valid image passes header, bounds, CRC and hash checks.
3. Bad CRC, bad hash, truncated images and invalid lengths are rejected.
4. The boot model never selects an invalid application.
5. An interruption at any update stage cannot make a partial image bootable.
6. With no valid application, the bootloader enters the documented recovery state.
7. Host tests run locally and in GitHub Actions.
8. The CMSIS build is reported separately after the target is selected.

## Evidence rules

A requirements document is not proof that a feature works. A host simulation does not prove physical Flash behaviour. A successful compile does not prove that the bootloader starts the application correctly.

Use PASS only when there is reproducible output or recorded hardware evidence. Otherwise use FAIL, BLOCKED or NOT RUN.

## Next steps

1. Confirm the STM32 board and record its exact MCU marking.
2. Get the matching datasheet, reference manual and CMSIS device pack.
3. Define the image header and Flash layout.
4. Write the host parser and malformed-image tests locally.
5. Write the boot-flow and interrupted-update simulation.
6. Add portable Embedded C modules and host tests.
7. Add the CMSIS target build after target confirmation.
8. Carry out the hardware test procedure and save UART logs when the board is available.
