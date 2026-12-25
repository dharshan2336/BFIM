# BFIM Test Report Template

Copy this template for each test session. Do not mark a test as passed without recorded evidence.

## Test identification

- Test ID:
- Test title:
- Date/time:
- Operator:
- Repository commit:
- Hardware revision:
- ESP32 firmware version/build:
- ATmega firmware version:
- Host utility version:
- Test environment:

## Configuration

- ESP32 board/module marking:
- ATmega part marking and signature:
- W25Q32 module/IC marking:
- OLED module and voltage rating:
- Adapter/regulator details:
- Measured supply rails:
- Serial port and baud rate:
- Package ID / firmware version:

## Test procedure

1.
2.
3.

## Expected result

Describe the required observable behaviour, including reset-interlock state.

## Observed result

Record actual output, measurements, serial logs and deviations.

## Evidence

- Log file:
- Photograph(s):
- Oscilloscope/multimeter capture:
- Test vector/package:
- CI run or commit link:

## Result

Choose one: **PASS / FAIL / BLOCKED / NOT RUN**

- Reason:
- Defect or follow-up issue:
- Reviewer:
- Review date:

## Security-specific observations

- Was the target held in reset before validation?
- Was any ISP erase/write attempted before signature acceptance?
- Did every failure path keep RESET asserted?
- Was the staged package re-read and verified?
- Did read-back match the approved image?
- Was RESET released only after success?
- Were ACK, package acceptance and update success reported distinctly?

A host-only unit test is not evidence of physical hardware validation. A successful transport ACK is not evidence of signature verification or successful programming.
