# Host Software and Toolchain

**Status:** Initial Python host reference utility implemented; seven host unit tests passed in GitHub Actions run #1. ESP32 interoperability is still pending.

## Implemented host utility

The code is in [software/host/](host/). It currently includes:

- ECDSA P-256 development key generation.
- BFIM package v1 creation and inspection.
- Package signature and digest verification.
- BFTR serial framing and upload with sequence/ACK handling.
- Seven host unit tests covering valid package, tampering, wrong key, wrong target, version-floor rejection, truncated package and oversized image.

See the [host utility guide](host/README.md) for installation and commands.

## Required tools

- Python 3.
- `cryptography` for ECDSA P-256 and package cryptography.
- `pyserial` for USB serial communication.
- AVR-GCC for compiling target firmware.
- AVRDUDE for target inspection/programming where required.
- VS Code is optional.

Install dependencies from this directory:

```bash
python -m pip install -r host/requirements.txt
```

You can also follow the instructions in [host/README.md](host/README.md).

## Host responsibilities

1. Accept and validate a target firmware binary.
2. Enforce the configured image-size ceiling.
3. Build the exact BFIM package v1 byte layout.
4. Sign the canonical package bytes using the host private key.
5. Verify and inspect packages before transfer.
6. Transfer BFTR frames with bounded payloads, sequence handling and retries.
7. Report transport acknowledgements separately from device verification/programming results.

## Security rules

- Keep private signing keys outside source control.
- Never embed the private key in ESP32 firmware.
- Provision only the trusted public key to the verifier.
- Use separate development and production keys.
- Host-side minimum-version checks are not secure anti-rollback.
- Never interpret frame ACK as package acceptance or update success.

## Pending work

- Add cross-platform test vectors and protocol conformance tests.
- Add host/ESP32 serial interoperability tests when receiver firmware exists.
- Define device result/status response semantics.
- Improve port discovery, timeout diagnostics and exportable operation logs.
- Pin toolchain and dependency versions after reproducible integration tests.

The successful CI run proves only that the host unit-test suite passed. It does not prove device interoperability or hardware security.
