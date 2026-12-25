# Host Software and Toolchain

**Status:** Initial Python host utility implemented; device interoperability and test execution pending.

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

Implemented reference utility: [software/host/bfim_host.py](host/bfim_host.py). The CLI supports key generation, package creation, inspection, signature verification and BFTR serial upload. See [host usage](host/README.md).

## Key management

- Generate and retain the ECDSA P-256 private key on the host in protected storage.
- Embed only the matching public key in the ESP32 verifier.
- Never commit private keys, passwords, tokens or signing secrets.
- Consider a separate test key for development and a controlled production-key provisioning process.

## Package format baseline

Package v1 is defined in [docs/package-format-and-transport.md](../docs/package-format-and-transport.md). It uses a fixed 68-byte unsigned header, 64-byte raw ECDSA P-256 signature and image bytes. BFTR serial framing is also specified there. ESP32 interoperability tests remain pending.
