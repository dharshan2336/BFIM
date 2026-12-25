# Verification and Validation Plan

**Status:** Planned tests. No results are claimed yet.

| ID | Test | Expected result |
|---|---|---|
| T01 | Valid package, valid trusted signature | Verification passes |
| T02 | Change one firmware byte after signing | Digest/signature check fails |
| T03 | Invalid signature | Package rejected |
| T04 | Signature from unknown key | Package rejected |
| T05 | Truncated package | Rejected safely |
| T06 | Oversized image | Rejected before programming |
| T07 | Invalid manifest / out-of-range offset | Rejected before flash access |
| T08 | Older firmware version | Rejected by version policy |
| T09 | SPI flash read/write mismatch | Programming blocked |
| T10 | ISP programming error | Target remains in reset |
| T11 | Target read-back mismatch | Target remains in reset |
| T12 | ESP32 reset or power loss during update | Target reset interlock remains safe |
| T13 | Successful programming and read-back | Target RESET released only after comparison succeeds |

## Evidence to record

For every test, record:
- Test ID and date.
- Hardware revision and component variants.
- ESP32 and target firmware versions.
- Input package identifier and test condition.
- Expected result and observed result.
- Serial logs and relevant measurements.
- Pass / fail / blocked status.

Do not mark tests as passed until performed on assembled hardware. Include power-interruption and reset-interlock testing before claiming fail-safe behavior.
