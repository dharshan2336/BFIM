# BFIM development plan

**Revision:** 2.1  
**Date:** 31 December 2026  
**Status:** STM32 requirements and design notes are in place. Software implementation has not started.

## Goal

Build an STM32 bootloader that checks an application image before running it. Test the image checks and boot decisions on the laptop first. Then build for the selected STM32 and verify the result on hardware.

## Project scope

The current project includes:
- An STM32 Cortex-M bootloader using CMSIS.
- Embedded C modules that can be tested on a host computer.
- Image header and length checks.
- CRC and cryptographic hash checks.
- Vector-table and application-address checks.
- Boot selection and recovery behaviour.
- A model of firmware updates interrupted by power loss.
- A CMSIS target build, UART logs and hardware tests after the board is confirmed.
- A test report and demonstration video after the tests have been run.

The board candidate is NUCLEO-F411RE. It has not yet been confirmed as purchased or available. The exact MCU, Flash map, erase geometry, CMSIS device pack, linker script, application slot layout and UART pins must be checked before target code is written.

The ESP32-to-ATmega design, its package format and BFTR transport remain in the repository as historical reference. They are not part of the current STM32 design.

## Work stages

### Stage 0: Confirm requirements and target

- Review the requirements in [requirements.md](requirements.md).
- Confirm the exact STM32 board and MCU marking.
- Get the device datasheet, reference manual and CMSIS device pack.
- Decide the bootloader and application Flash regions.
- Define the image header, CRC settings, hash coverage and update commit rule.

**Complete when:** the target and image format are documented and reviewed.

### Stage 1: Write the host image parser

- Define a fixed, versioned image header.
- Parse a byte buffer using an explicit target configuration.
- Check magic, version, header size, image length and address ranges.
- Add CRC and hash test vectors.
- Reject truncated, oversized and malformed images.

**Complete when:** valid fixtures pass and every invalid fixture in the test matrix is rejected.

### Stage 2: Model boot and update behaviour

- Model reset, image scan, validation, boot selection and recovery.
- Keep image validity separate from update commit state.
- Simulate power loss during erase, write, validation and commit.
- Check that incomplete images are never selected.
- Define what happens when no valid image is available.

**Complete when:** the boot matrix and interruption tests pass.

### Stage 3: Write the portable Embedded C modules

- Add fixed-width types and safe byte decoding.
- Implement header parsing, bounds checks, CRC and the hash interface.
- Implement boot policy and update-state logic.
- Keep Flash and MCU-specific code behind platform interfaces.
- Compile the portable code on the laptop with strict warnings.

**Complete when:** the host compiler builds the modules and their tests pass.

### Stage 4: Add STM32/CMSIS support

- Add the selected CMSIS device headers and startup code.
- Write the linker script and memory-region checks.
- Implement Flash read, erase and program operations for the selected MCU.
- Configure vector-table relocation and application hand-off.
- Add UART diagnostics.
- Record the compiler, toolchain and device-pack versions.

**Complete when:** the target builds and the linker map shows no memory overlap. A successful build does not count as a hardware test.

### Stage 5: Run verification

- Test valid and malformed images.
- Test bad CRC, bad hash and invalid lengths.
- Test vector-table and boot-selection rules.
- Inject interruption at each update stage.
- Save local test output and CI results.
- Run hardware tests and save UART logs when the board is available.

Report each test as PASS, FAIL, BLOCKED or NOT RUN.

### Stage 6: Finish the project records

- Update diagrams after the board and Flash layout are confirmed.
- Write the hardware test procedure.
- Complete the test report and known-limitations section.
- Record a demo video after the demonstration works consistently.

## Test matrix

| Test | Expected result |
|---|---|
| Valid header, length, CRC and hash | Accept |
| Bad magic or unsupported format | Reject |
| Truncated header | Reject |
| Image shorter than declared length | Reject |
| Declared length exceeds buffer or slot | Reject |
| Offset/length arithmetic overflows | Reject |
| Bad CRC | Reject |
| Bad hash | Reject |
| Invalid vector table or reset handler | Reject |
| Invalid application selected | Must never happen |
| Power loss before image write | Existing valid image remains eligible |
| Power loss during image write | Partial image is ignored |
| Power loss before commit | New image is not selected |
| Power loss after valid commit | Apply the documented commit policy |
| No valid image | Enter recovery/fail-safe state |

## Local development and GitHub

Run the host tests locally from a clean Python environment. Build and test the portable C modules with a host compiler. Add the STM32 build after the target is confirmed.

The agreed workflow is to develop and test locally first, then upload changes to GitHub. Do not mark hardware tests as passed without hardware evidence.

## Current status

| Workstream | Status |
|---|---|
| Project 07 requirements | Draft updated |
| STM32 target | NUCLEO-F411RE recommended; confirmation pending |
| Image format | Not frozen |
| Host image parser | Not started |
| Boot-flow simulation | Not started |
| Portable Embedded C | Not started |
| CMSIS target build | Waiting for target confirmation |
| Hardware validation | Waiting for board and implementation |
| Test report and demo | Templates/plans only |
