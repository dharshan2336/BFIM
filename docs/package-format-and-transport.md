# Previous BFIM package format and BFTR transport

**Specification:** BFIM-PROT-001, revision 1.0  
**Status:** Historical implementation for the ESP32-to-ATmega prototype. It is not the STM32 Project 07 image format or transport protocol.

## 1. Scope

This document records the package bytes and serial framing used by the earlier host utility. The target was an ATmega328P controlled by an ESP32. The current project uses an STM32 bootloader, so these definitions must not be reused as STM32 requirements.

The old design used the ESP32 as an external programming gate. The ATmega328P did not provide an assumed immutable secure-boot root, and direct access to its ISP interface could bypass the gateway.

## 2. Previous package v1

All integers were unsigned little-endian unless stated otherwise. The old package layout was:

`[68-byte unsigned header][64-byte raw ECDSA signature][image bytes]`

The unsigned header contained:
- Magic: ASCII `BFIM`.
- Format version: 1.
- Header size: 132 bytes.
- Target ID: 16-byte ASCII field, default `ATMEGA328P`.
- Firmware version: uint32.
- Image length: uint32, from 1 to 32768 bytes.
- SHA-256 digest: 32 bytes.
- CRC-32/ISO-HDLC: uint32.

The signature was 64 bytes, encoded as big-endian `r[32] || s[32]`, for ECDSA P-256. It covered the unsigned header followed by the exact image bytes.

## 3. Previous BFTR serial framing

The old frame contained:
- Four-byte magic `BFTR`.
- One-byte frame type.
- Two-byte little-endian sequence number.
- Two-byte little-endian payload length.
- Payload of up to 1024 bytes.
- Four-byte little-endian CRC-32.

The defined frame types were BEGIN, DATA, FINISH, ACK and NACK. The receiver was expected to reject invalid lengths, gaps and conflicting duplicate data. A frame ACK only meant that a frame was accepted.

## 4. Security limits

CRC-32 detects accidental corruption. SHA-256 identifies image contents. ECDSA verifies that the signed package matches the configured public key.

A minimum version stored only in rewritable external flash is not trusted anti-rollback state. Direct ISP access could bypass the ESP32 update gate.

## 5. Current STM32 work

The STM32 project needs its own versioned image format and transfer protocol. The target identifier, header fields, CRC parameters, hash coverage, signature policy, Flash layout and commit rules must be defined for the selected STM32 device.

The old implementation is in [software/host/bfim_host.py](../software/host/bfim_host.py). It remains available for reference and must not be described as an STM32 validator.
