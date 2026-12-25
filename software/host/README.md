# BFIM Host Utility

Python host-side package builder, verifier and BFTR serial uploader.

## Install

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Generate a development keypair

```bash
python bfim_host.py keygen --private keys/dev_private.pem --public keys/dev_public.pem
```

Keep the private key offline/protected and never commit it. Add key paths to .gitignore. The included key generation is for development only.

## Package an AVR binary

```bash
python bfim_host.py package --image build/firmware.bin --version 1 --private keys/dev_private.pem --out build/update.bfim
```

## Verify before upload

```bash
python bfim_host.py verify --package build/update.bfim --public keys/dev_public.pem
```

## Inspect without authenticating

```bash
python bfim_host.py inspect --package build/update.bfim
```

Inspection is not verification. Use the verify command to authenticate a package.

## Upload

```bash
python bfim_host.py upload --package build/update.bfim --port COM12 --baud 115200
```

Linux example: `--port /dev/ttyUSB0`.

The uploader implements BFTR framing and waits for per-frame ACK. The ESP32 receiver is not yet implemented; a successful serial transfer must not be interpreted as successful firmware verification/programming.

## Tests

```bash
python -m unittest -v
```

## Limitations

- Host package v1 is implemented as a reference implementation; ESP32 interoperability is pending.
- Version floor supplied to host verification is a local check, not secure anti-rollback.
- The 32 KiB image limit assumes direct ISP programming of the full ATmega328P flash with no bootloader reservation; confirm the actual target memory map/fuses before release.
- Do not use a real production signing key in development.
