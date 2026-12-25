# BFIM package format and host transport protocol

**Specification:** BFIM-PROT-001, revision 1.0 (implementation baseline)  
**Status:** Host-side format implementation supplied; ESP32 receiver not yet implemented or hardware-tested.

## 1. Scope and security boundary

This specification defines the package bytes and host-to-ESP32 transfer framing. It does not define a secure bootloader for the ATmega itself: the ATmega328P has no assumed immutable secure-boot root. BFIM is an external programming gate. An attacker able to reprogram the target outside BFIM can bypass this gateway unless the target's physical programming interface is controlled.

The ESP32 must hold the target in a hardware-default reset state during reception, validation and programming. The reset interlock is a separate hardware safety requirement.

## 2. Package v1

All integers are unsigned little-endian unless explicitly stated. The package is exactly:

`[68-byte unsigned header][64-byte raw ECDSA signature][image bytes]`

### 2.1 Unsigned header (68 bytes)

| Offset | Size | Field | Rule |
|---:|---:|---|---|
| 0 | 4 | Magic | ASCII `BFIM` |
| 4 | 2 | Format version | 1 |
| 6 | 2 | Header size | 132 |
| 8 | 16 | Target ID | ASCII, NUL-padded; v1 default `ATMEGA328P` |
| 24 | 4 | Firmware version | Monotonic uint32 chosen by release process |
| 28 | 4 | Image length | 1..32768 bytes |
| 32 | 32 | Image SHA-256 | SHA-256 of exact image bytes |
| 64 | 4 | Image CRC-32 | CRC-32/ISO-HDLC of exact image bytes |

The 64-byte signature follows at offset 68: `r[32] || s[32]`, each integer big-endian, representing ECDSA over NIST P-256.

### 2.2 Signature input

ECDSA-SHA256 signs the concatenation:

`unsigned_header[0:68] || image[0:image_length]`

The signature field itself is excluded. The image digest and CRC are inside the signed header. The verifier must validate exact package length, target ID, format version, header size and image bounds before cryptographic processing.

### 2.3 Validation order

1. Check minimum package size.
2. Check magic, format version and header size.
3. Check target identifier.
4. Check image length is nonzero and no greater than 32768.
5. Require exact total length = 132 + image length; reject trailing or missing bytes.
6. Recompute CRC-32 and SHA-256 over the image.
7. Verify ECDSA P-256 signature over unsigned header concatenated with image.
8. Apply the version policy using trusted monotonic state, if implemented.
9. Only then permit ISP erase/program operations.

CRC-32 detects accidental corruption; it is not authentication. SHA-256 is a digest, not a signature. ECDSA authenticates the signed content relative to the provisioned public key.

## 3. BFTR serial frame

Frame layout:

| Field | Size | Encoding |
|---|---:|---|
| Magic | 4 | ASCII `BFTR` |
| Type | 1 | uint8 |
| Sequence | 2 | uint16 little-endian |
| Payload length | 2 | uint16 little-endian, maximum 1024 |
| Payload | 0..1024 | bytes |
| CRC | 4 | uint32 little-endian |

CRC-32/ISO-HDLC covers `type || sequence || payload_length || payload`; the magic and CRC field are excluded.

### 3.1 Frame types

| Type | Name | Payload |
|---:|---|---|
| 0x01 | BEGIN | package total length: uint32 LE |
| 0x02 | DATA | package offset uint32 LE followed by 1..512 package bytes |
| 0x03 | FINISH | empty |
| 0x80 | ACK | one status byte; 0 means accepted |
| 0x81 | NACK | implementation-defined nonzero error code |

The receiver echoes the request sequence in ACK/NACK. The host retries a timed-out request with the same sequence and identical bytes. The receiver must make duplicate handling idempotent: a repeated DATA frame with the same offset and identical bytes must not corrupt staging; conflicting duplicate content must be rejected.

### 3.2 Transaction rules

- BEGIN is accepted only when no transfer is active; package length must be between 133 and 328? **Correction: the exact allowed maximum is 132 + 32768 = 32900 bytes.**
- DATA offsets must be contiguous and within the declared package length. The receiver rejects gaps, overlaps with different bytes, out-of-range writes and data after completion.
- FINISH is accepted only when exactly the declared number of package bytes have been received.
- Transfer ACK means only that the frame was accepted/staged. It does not mean signature verification, ISP programming or target release succeeded.
- Device status/result reporting after FINISH must be a separately defined application response in the ESP32 implementation.

## 4. Version policy limitation

A minimum version supplied by the host or stored only in rewritable W25Q32 flash is not trusted anti-rollback state. Until a protected monotonic counter or equivalent is selected and validated, version checking is a demo policy only and must not be represented as secure anti-rollback.

## 5. Interoperability vectors

The host implementation is in `software/host/bfim_host.py`. Unit tests are in `software/host/test_bfim_host.py`. The ESP32 implementation must use the exact field offsets, endianness, signature coverage and raw signature encoding defined here.
