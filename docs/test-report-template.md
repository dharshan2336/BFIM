# BFIM Project 07 Test Report

Copy this template for each verification session. Mark a test PASS only when its result is supported by reproducible output or recorded evidence.

## Test identification

- Test ID / test group:
- Test title:
- Date and time:
- Operator:
- Repository commit:
- Host OS:
- Python/compiler/toolchain versions:
- STM32 target part and board (or NOT SELECTED):
- Firmware build identifier:
- Test fixture/image identifier:

## Test configuration

- Image format revision:
- Header size and declared image length:
- Configured flash/application range:
- CRC algorithm and parameters:
- Hash algorithm:
- Vector-table/application address configuration:
- Simulation scenario or fault-injection point:

## Procedure

1.
2.
3.

## Expected result

State whether the image should be accepted or rejected, which boot state should be selected, and what should happen after an interruption.

## Observed result

Record command output, test logs, return codes and differences from the expected result.

## Evidence

- Host test log:
- CI run:
- Compiler output:
- Linker map:
- UART log:
- Photograph / hardware capture (if applicable):
- Fixture or simulation input:

## Result

Choose one: **PASS / FAIL / BLOCKED / NOT RUN**

- Reason:
- Defect / follow-up:
- Reviewer:
- Review date:

## Evidence boundaries

- A host simulation does not prove physical flash behaviour.
- A successful CMSIS build does not prove that boot selection works on hardware.
- A UART message is diagnostic evidence, not proof of image authenticity.
- Physical power-interruption behaviour must be tested separately before it is claimed.
