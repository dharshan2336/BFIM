# Firmware Architecture and Security Requirements

**Status:** Architecture proposal; implementation not yet verified.

## ESP32 responsibilities

- Receive framed package data over USB serial.
- Hold the ATmega328P target in reset throughout verification and programming.
- Validate manifest schema, lengths and address bounds before memory operations.
- Store package in W25Q32 external SPI flash.
- Calculate CRC-32 and SHA-256.
- Verify ECDSA P-256 signature using a provisioned trusted public key.
- Enforce accepted firmware version policy.
- Program the ATmega328P through ISP.
- Read back target flash and compare with the approved image.
- Release target RESET only after all checks pass; otherwise remain fail-closed.

## Host responsibilities

- Compile target firmware with AVR-GCC.
- Create a deterministic firmware package and manifest.
- Sign the specified canonical bytes / digest with ECDSA P-256 using the private key.
- Transfer the package over serial and report transfer status.

## Cryptographic rules

- CRC-32 detects accidental corruption only; it is not an authenticity check.
- SHA-256 provides the digest of the precisely specified signed content.
- ECDSA P-256 signature verification authenticates the package relative to the trusted public key.
- The private key must remain on the host in protected storage. Never embed it in ESP32 firmware or commit it to this repository.
- Implement package v1 exactly as defined in [docs/package-format-and-transport.md](../docs/package-format-and-transport.md): 68-byte unsigned header, 64-byte raw r||s signature, then image; sign unsigned_header || image.
- Reject malformed, truncated, oversized and out-of-range packages before using their fields or writing flash.

## Anti-rollback

A minimum version stored only in rewritable external SPI flash is not a strong anti-rollback control. A robust implementation needs protected monotonic storage or equivalent trusted non-volatile state. Document the threat model and recovery policy.

## Fail-closed behavior

On invalid package, invalid signature, version rejection, storage error, ISP failure, read-back mismatch or internal error, keep target RESET asserted. The reset circuit must also default to asserted if the ESP32 is unpowered or held in reset.

## Proposed memory layout

- Manifest: 0x000000
- Firmware image: 0x001000
- Proposed target image maximum: 32 KB

The package v1 and BFTR serial framing are specified in [docs/package-format-and-transport.md](../docs/package-format-and-transport.md). ESP32 parsing/transport implementation remains outstanding.
