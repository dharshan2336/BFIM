# Host software and toolchain

**Status:** The Python utility in this folder belongs to the earlier ATmega/ESP32 design. It is retained for reference. The STM32 image parser and simulator have not been written yet.

## Existing host utility

The files in [software/host](host/) contain the old package builder and serial uploader. They support:
- ECDSA P-256 development key generation.
- Creation and inspection of BFIM package v1.
- Package signature and digest verification.
- BFTR serial framing and upload.
- Seven unit tests for the old package format.

These tests cover the ATmega328P package format. They do not test the STM32 image format or STM32 boot process.

## Dependencies

The old utility uses:
- Python 3.
- `cryptography` for ECDSA and package checks.
- `pyserial` for serial communication.

Install the old utility's dependencies from `software/host/`:

```bash
python -m pip install -r requirements.txt
```

AVR-GCC and AVRDUDE were listed for the previous ATmega target. They are not part of the STM32 toolchain.

## Work planned for Project 07

The new host tools will:
1. Build valid and malformed STM32 image fixtures.
2. Parse the versioned STM32 image header.
3. Check lengths and memory bounds.
4. Verify CRC and the selected cryptographic hash.
5. Check vector-table values against a target configuration.
6. Simulate boot selection and interrupted updates.
7. Report test results with the input, expected result and observed result.

The image format and target memory map must be agreed before the parser is treated as final.

## Key handling in the old utility

The old signing utility must keep private keys outside source control. Its host-side minimum-version option is not trusted anti-rollback protection. A transport ACK only confirms frame receipt; it does not mean a package was accepted or a target was programmed.

These rules describe the old package utility. They are not yet an implementation of STM32 key management.
