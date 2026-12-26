# BFIM Completion Record — Project 07

**Record date:** 26 December 2026  
**Repository:** https://github.com/dharshan2336/BFIM  
**Overall status:** **Requirements and architecture transition in progress. STM32 implementation and validation have not yet started.**

## 1. Current project direction

The active Project 07 requirements specify an STM32/CMSIS bootloader using modular Embedded C. The project must validate firmware images, check CRC/hash, manage boot selection and recover safely from interrupted updates. Host tests and simulation are required before hardware validation.

The exact STM32 MCU/board is not yet selected. No STM32-specific memory addresses, erase geometry, vector offset, CMSIS device header or linker configuration is approved.

## 2. Superseded architecture

The earlier ESP32-WROOM-32 + ATmega328P + W25Q32 design, ATmega package v1 and BFTR transport are retained in the repository as historical/reference material. They are not the current Project 07 architecture.

The user has not purchased the ATmega328P-PU DIP-28 or W25Q32 breakout. Those parts belonged to the earlier concept and are not blockers for STM32 host parser, test or simulation work.

## 3. Documentation changes in this revision

- README updated to describe the STM32/CMSIS Project 07 direction.
- System requirements replaced with testable image-validation, boot-selection and interrupted-update requirements.
- Architecture decision records updated to mark the STM32/CMSIS direction current and the ESP32/ATmega concept superseded.
- Master development plan reorganised into requirements, host parser, simulation, portable C core, CMSIS integration and verification stages.
- Firmware README updated with portable-core and target-layer responsibilities.
- Host README now identifies the existing AVR utility as legacy.
- Verification plan expanded with malformed-image, boot-selection and interrupted-update cases.
- Test report template updated for host, target build, simulation and future UART evidence.
- Added STM32/CMSIS architecture document with decision flow, software boundaries and target-selection dependencies.

## 4. Workstream status

| Workstream | Status | Evidence still required |
|---|---|---|
| Project 07 requirements | Draft baseline updated | Review and approval |
| STM32 target selection | Open | Exact part/board and documentation |
| Image format | Not frozen | Header, CRC/hash coverage, signature policy and commit semantics |
| Host image parser | Not started | Source, fixtures and passing tests |
| Boot-flow simulation | Not started | State model and passing test matrix |
| Interrupted-update model | Not started | Fault injection at every transition |
| Portable Embedded C core | Not started | Host compiler build and unit tests |
| CMSIS target build | Blocked | Target selection, device pack, startup and linker configuration |
| Hardware validation | Blocked | Target hardware and test procedure |
| UART evidence/demo | Not started | Working target and recorded logs |

## 5. Acceptance criteria

1. Every malformed test image is rejected.
2. A valid image passes header, bounds, CRC and hash validation.
3. Bad CRC, bad hash, truncated image and invalid length are rejected.
4. The simulated bootloader never selects an invalid application.
5. An interruption at every update stage never makes a partial image bootable.
6. If no valid application exists, the bootloader enters the documented recovery/fail-safe state.
7. Host tests run reproducibly and in GitHub Actions.
8. CMSIS target build is recorded separately and only after the exact STM32 target is selected.

## 6. Evidence rules

- Requirements and architecture documents are not implementation evidence.
- A host simulation is not proof of physical flash behaviour.
- A successful CMSIS compile is not proof of correct hardware boot selection.
- UART logs are diagnostic evidence and must identify the build and decision result.
- Mark unexecuted tests as BLOCKED or NOT RUN, never PASS.

## 7. Next engineering actions

1. Confirm the exact STM32 MCU or development board.
2. Obtain the corresponding datasheet, reference manual and CMSIS device pack.
3. Freeze the image header and flash layout based on that device.
4. Implement the host parser and malformed-image tests locally.
5. Implement the boot-flow and interrupted-update simulation.
6. Implement portable Embedded C modules and host compiler tests.
7. Add the CMSIS target build and UART diagnostics.
8. Complete hardware test procedure and capture physical evidence when the target board is available.
