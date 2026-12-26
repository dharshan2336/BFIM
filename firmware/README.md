# Firmware Architecture and Security Requirements

**Status:** Architecture proposal; implementation has not yet been verified.

## ESP32 responsibilities

- Receive framed package data over USB serial.
- Keep the ATmega328P target in reset throughout verification and programming.
- Check the manifest schema, lengths and address bounds before memory operations.
- Store the package in W25Q32 external SPI flash.
- Calculate CRC-32 and SHA-256.
- Verify the ECDSA P-256 signature using a provisioned trusted public key.
- Enforce the accepted firmware version policy.
- Program the ATmega328P through ISP.
- Read back target flash and compare it with the approved image.
- Release target RESET only after all checks pass. Otherwise, remain fail-closed.

## Host responsibilities

- Compile target firmware with AVR-GCC.
- Create a deterministic firmware package and manifest.
- Sign the specified canonical bytes / digest with ECDSA P-256 using the private key.
- Transfer the package over serial and report transfer status.

## Cryptographic rules

- CRC-32 detects accidental corruption only. It does not authenticate firmware.
- SHA-256 calculates the digest of the precisely defined signed content.
- ECDSA P-256 signature verification authenticates the package against the trusted public key.
- Keep the private key on the host in protected storage. Never put it in ESP32 firmware or commit it to this repository.
- Follow package v1 exactly as defined in [docs/package-format-and-transport.md](../docs/package-format-and-transport.md): 68-byte unsigned header, 64-byte raw r||s signature, then image; sign unsigned_header || image.
- Reject malformed, truncated, oversized and out-of-range packages before using their fields or writing flash.

## Anti-rollback

A minimum version stored only in rewritable external SPI flash is not a strong anti-rollback control. A robust implementation needs protected monotonic storage or equivalent trusted non-volatile state. The threat model and recovery policy must be documented.

## Fail-closed behaviour

If the package is invalid, the signature fails, the version is rejected, storage reports an error, ISP programming fails, read-back does not match or an internal error occurs, keep target RESET asserted. The reset circuit must also default to asserted if the ESP32 is unpowered or held in reset.

## W25Q32 staging layout

Store package v1 contiguously from W25Q32 offset 0x000000: 68-byte unsigned header, 64-byte raw signature, then image bytes. Exact package length is 132 + image length; maximum package size is 32900 bytes at the provisional 32768-byte image limit.

The 32768-byte image limit assumes direct ISP programming of the full ATmega328P flash. Confirm the final application/bootloader memory map and fuse configuration before release.

The package v1 and BFTR serial framing are specified in [docs/package-format-and-transport.md](../docs/package-format-and-transport.md). ESP32 parsing/transport implementation remains outstanding.
