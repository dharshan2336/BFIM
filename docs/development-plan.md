# BFIM Master Development Plan — Project 07

**Plan revision:** 2.0  
**Prepared:** 26 December 2026  
**Status:** Active — STM32/CMSIS requirements baseline established; host implementation not yet started

## Mission

Build an STM32/CMSIS bootloader that validates an application image and selects it only when its structure, bounds and integrity checks pass. Verify the decision logic with host-side tests and a simulated boot-flow, including interrupted updates.

## Scope

### Included

- STM32 Cortex-M bootloader using CMSIS.
- Modular Embedded C with a portable host-testable core.
- Vector-table, flash-layout and application hand-off handling.
- Versioned image header and bounded parser.
- CRC and cryptographic hash validation.
- Explicit boot selection and update commit state.
- Host malformed-image tests.
- Simulated boot-flow and interrupted-update fault injection.
- CMSIS target build, UART/logging, hardware test procedure and evidence.
- README, GitHub Actions, test report and demo video.

### Not yet selected

The STM32 part number/board, exact CMSIS device pack, flash erase geometry, memory addresses, application slot strategy, debug interface and UART instance. These are blocking inputs for target-specific code, not for host parser/simulation work.

### Historical scope

The previous ESP32-WROOM-32 + ATmega328P + W25Q32 architecture and BFTR package/transport are preserved as legacy reference only. The ATmega328P-PU and W25Q32 breakout remain unpurchased. They are not required for the current host-side STM32 work.

## Work plan

### Stage 0 — Requirements and target decision

- Maintain measurable requirements in docs/requirements.md.
- Confirm exact STM32 part and development board.
- Obtain datasheet, reference manual, CMSIS device pack and memory map.
- Decide bootloader size, application slot(s), vector offset and recovery policy.
- Specify image header fields, byte order, CRC parameters and hash coverage.

**Exit:** Target and image format are recorded; device-specific memory layout is reviewed.

### Stage 1 — Host image parser

- Define a fixed, versioned image header.
- Implement a parser that accepts a byte buffer and a target configuration.
- Check magic, version, header size, image length and overflow-safe ranges.
- Verify CRC and hash using explicit test vectors.
- Reject malformed, truncated, oversized and out-of-range images.
- Keep the parser independent of file I/O and STM32 registers.

**Exit:** Valid fixtures pass; every malformed fixture in the test matrix is rejected.

### Stage 2 — Boot-flow simulation

- Model reset, image scan, validation, selection, hand-off and recovery.
- Represent image validity and update commit state separately.
- Inject interruption before, during and after each write/validation/commit stage.
- Assert that no incomplete or invalid image is selected.
- Define behaviour when neither primary nor fallback image is valid.

**Exit:** Automated state-matrix and interruption tests pass.

### Stage 3 — Portable Embedded C core

- Implement fixed-width types and explicit byte decoding.
- Add image-header parser, bounds helpers, CRC, hash interface and boot policy.
- Separate storage and platform interfaces from decision logic.
- Compile portable modules for host tests with strict warnings.
- Add unit tests for boundary values and malformed buffers.

**Exit:** Portable core builds on host and passes unit tests.

### Stage 4 — STM32/CMSIS target integration

- Add selected CMSIS device headers and startup code.
- Add linker script and memory-region assertions.
- Implement flash read/program/erase interface for the exact device.
- Configure vector-table relocation and application hand-off.
- Add UART diagnostics and watchdog/error handling.
- Build reproducibly with pinned toolchain and device pack.

**Exit:** Target build succeeds and map file confirms no memory overlap. Hardware tests remain separate evidence.

### Stage 5 — Verification and evidence

- Run malformed-image, bad CRC, bad hash and invalid-length tests.
- Run valid-image acceptance tests.
- Run boot-selection state matrix.
- Run interrupted-update fault injection at every transition.
- Add fuzz/property tests where practical.
- Record CI output and test report.
- When hardware is available, capture UART logs and run the hardware procedure.

**Exit:** All host acceptance criteria pass; target build and hardware tests are separately reported as PASS, FAIL, BLOCKED or NOT RUN.

### Stage 6 — Documentation and demonstration

- Finalize architecture and memory-layout diagrams.
- Write hardware test procedure and UART/log capture instructions.
- Complete README, test report and known-limitations section.
- Record demo video only after a reproducible demonstration is available.

**Exit:** Deliverables are complete and claims match the evidence.

## Required test matrix

| Test | Expected result |
|---|---|
| Valid header, length, CRC and hash | Image accepted |
| Bad magic or unsupported format | Rejected |
| Header shorter than required | Rejected |
| Image truncated relative to declared length | Rejected |
| Declared length exceeds buffer or slot | Rejected |
| Integer overflow in offset/length | Rejected |
| Bad CRC | Rejected |
| Bad hash | Rejected |
| Invalid vector table / entry point | Rejected |
| Invalid application selected | Must never occur |
| Power loss before image write | Existing valid image remains selected |
| Power loss during image write | Partial image is not selected |
| Power loss before commit | New image is not selected |
| Power loss after valid commit | Boot decision follows documented commit policy |
| No valid image exists | Enter recovery/fail-safe state |

## CI and local workflow

- Run host tests from a clean Python environment.
- Compile portable C modules with a host compiler and strict warnings.
- Run simulation and fault-injection tests.
- Add target build job only after the STM32 device/toolchain is selected.
- Upload reviewed, locally verified changes to GitHub; do not mark unrun hardware tests as passed.

## Current project status

| Workstream | Status |
|---|---|
| Project 07 requirements | Baseline drafted |
| STM32 target selection | Open |
| Image format | To be specified |
| Host image parser | Not started |
| Boot-flow simulation | Not started |
| Portable Embedded C core | Not started |
| CMSIS target build | Blocked on target selection |
| Hardware validation | Blocked on target selection and hardware |
| Test report/demo | Templates/evidence pending |
