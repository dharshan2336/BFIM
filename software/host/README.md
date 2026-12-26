# Host Software — Project 07

The current Project 07 host-side deliverable is an image parser, malformed-image test suite and boot-flow/interrupted-update simulation. These modules are not implemented yet.

## Planned host modules

- Image fixture builder for valid and malformed test inputs.
- Fixed-header parser with strict length and bounds validation.
- CRC and cryptographic hash verification.
- Vector-table and application-range validation against a target configuration.
- Boot-selection model.
- Interrupted-update fault-injection model.
- Test runner with clear PASS / FAIL / BLOCKED / NOT RUN reporting.

The image format and exact target memory map must be specified before the parser is frozen. Do not assume the legacy ATmega image limit or ESP32 package layout.

## Local development

Use a dedicated virtual environment for Python tests. Keep test fixtures reproducible and do not store private keys or generated secrets in the repository.

## Legacy AVR utility

The existing Python host utility implements the previous ATmega328P package v1 and BFTR serial upload design. It is retained as historical reference and is not the Project 07 STM32 image parser. Do not use its ATMEGA328P target ID, 32-KB image limit or package layout for the new STM32 work.

The previous host dependencies and tests remain available for regression/reference purposes until the STM32 host implementation is added.
