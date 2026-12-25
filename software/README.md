# Host Software and Toolchain

**Status:** Requirements and tool choices; host utility not implemented yet.

## Required tools

- Python 3
- `cryptography` Python package for key handling and ECDSA signing
- `pyserial` Python package for USB serial transfer
- AVR-GCC for compiling ATmega328P firmware
- AVRDUDE for AVR device operations where required
- Visual Studio Code (optional editor)

Install Python dependencies:

```bash
python -m pip install cryptography pyserial
```

## Planned host utility modules

- `build/`: invokes or documents the AVR build process.
- `package/`: validates input binary and builds deterministic manifest + image package.
- `signing/`: creates signatures using the developer's private key.
- `transport/`: serial framing, transfer, timeout and retry handling.
- `cli/`: command-line interface and human-readable status.

These are suggested modules, not files that already exist.

## Key management

- Generate and retain the ECDSA P-256 private key on the host in protected storage.
- Embed only the matching public key in the ESP32 verifier.
- Never commit private keys, passwords, tokens or signing secrets.
- Consider a separate test key for development and a controlled production-key provisioning process.

## Package format still to define

Specify magic/header, format version, firmware version, image length, target identifier, digest, signature algorithm identifier, canonical signed bytes, signature encoding and integrity checks. Reject oversized and malformed packages.
