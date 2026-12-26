# BFIM System Requirements — Project 07

**Revision:** 0.2  
**Date:** 26 December 2026  
**Status:** Draft baseline for STM32/CMSIS implementation

## 1. Purpose and scope

BFIM validates an application image before the bootloader selects it for execution. The project is focused on STM32 Cortex-M engineering using CMSIS and modular Embedded C. Current work includes a host-side image parser, simulated boot-flow, interrupted-update model, target build and verification evidence.

The exact STM32 part number and board have not been selected. Device-specific addresses, erase geometry, vector-table offset and linker settings remain TBD until that choice is made.

## 2. Functional requirements

| ID | Requirement | Verification |
|---|---|---|
| FR-001 | The image parser shall validate the complete fixed header before using any field. | Host unit tests |
| FR-002 | The parser shall reject unknown format versions, bad magic values and unsupported header sizes. | Malformed-image tests |
| FR-003 | The parser shall validate image length and all offset/length arithmetic against the supplied buffer and configured flash bounds. | Boundary and fuzz tests |
| FR-004 | The validator shall calculate and compare the specified CRC over the defined image region. | CRC test vectors |
| FR-005 | The validator shall calculate and compare the specified cryptographic hash over the defined image region. | Hash test vectors |
| FR-006 | CRC failure, hash failure or malformed metadata shall result in image rejection. | Negative tests |
| FR-007 | The boot decision shall select an application only when all required validation checks pass. | Boot-flow simulation |
| FR-008 | The boot decision shall never select an invalid, truncated or incomplete application. | State-matrix tests |
| FR-009 | The update model shall represent an update interrupted at every defined write/commit stage. | Fault-injection simulation |
| FR-010 | After interruption, boot selection shall choose only a fully validated committed image or enter the defined recovery/fail-safe state. | Interrupted-update model |
| FR-011 | The implementation shall separate image parsing, integrity checks, boot policy, flash access and platform startup. | Code review and unit tests |
| FR-012 | The embedded target build shall use the selected STM32 device's CMSIS device headers and startup/linker configuration. | Reproducible target build |
| FR-013 | The bootloader shall validate vector-table alignment and application entry addresses against the selected device and memory map before hand-off. | Parser and target tests |
| FR-014 | The bootloader shall emit useful UART diagnostics for validation and boot decisions without changing the decision outcome. | Log review |
| FR-015 | Test output shall distinguish PASS, FAIL, BLOCKED and NOT RUN. | Test report review |

## 3. Security and safety requirements

| ID | Requirement | Verification |
|---|---|---|
| SR-001 | CRC shall be described as an accidental-corruption check, not authentication. | Documentation and review |
| SR-002 | The cryptographic hash shall be used for image integrity identification; a hash alone shall not be described as proof of an authorized signer. | Documentation and review |
| SR-003 | Any authenticity requirement shall identify a signature algorithm, trust anchor, signed fields and key-provisioning approach before implementation. | Architecture decision |
| SR-004 | All parsing and flash-range calculations shall be bounds-checked before dereferencing or writing. | Unit, boundary and fuzz tests |
| SR-005 | An interrupted or partially written image shall never become bootable merely because its header is present. | Fault-injection simulation |
| SR-006 | Boot selection shall require an explicit valid/committed state and successful integrity validation. | State-machine tests |
| SR-007 | Recovery behaviour shall be deterministic when no valid application exists. | Boot-flow tests |

## 4. Target-specific requirements — pending device selection

The following must be taken from the exact STM32 reference manual, datasheet and CMSIS device pack:

- Flash base, total size, page/sector erase geometry and programming granularity.
- Bootloader region and application slot address/size.
- Whether one or two application slots are feasible.
- Vector-table alignment and VTOR support/requirements.
- SRAM range and stack pointer validation.
- Reset handler and interrupt vector address validation.
- Linker script, startup file, clock configuration and UART instance.
- Any read-while-write, bank swap or option-byte constraints.

No numerical address or sector size is approved until the target is chosen.

## 5. Measurable acceptance criteria

1. Every malformed test image in the defined test matrix is rejected.
2. A valid image with a correct header, length, CRC and hash is accepted by the host validator.
3. Bad CRC, bad hash, truncated image and invalid length are rejected.
4. The simulated bootloader never selects an invalid application.
5. An interruption injected at every update stage never causes a partial image to be selected.
6. When no valid image is available, the model enters the documented recovery/fail-safe state.
7. Host tests run reproducibly from a clean environment and in GitHub Actions.
8. The CMSIS target build succeeds after the STM32 part and toolchain are selected; until then it is BLOCKED, not passed.

## 6. Deliverables

- Requirements and acceptance criteria.
- Architecture/block diagram and target-specific flash layout.
- Modular Embedded C bootloader.
- CMSIS target build configuration.
- Host image parser and malformed-image tests.
- Simulated boot-flow and interrupted-update model.
- Hardware test procedure.
- UART/log evidence.
- README and GitHub CI.
- Test report and demo video.

## 7. Procurement and current constraints

The previously discussed ATmega328P-PU DIP-28 and W25Q32 SPI flash breakout have not been purchased. Those parts belonged to the earlier ESP32-to-ATmega concept and are not prerequisites for the current STM32 host-side parser, test suite or simulation work.

The STM32 target board/part is also not yet recorded as selected. Hardware-specific implementation and physical validation remain blocked until the target is confirmed.
