# Verification and Validation Plan

**Status:** Seven host unit tests passed in GitHub Actions run #1 (2026-12-25, run ID 51712442520). Hardware validation tests are still planned. No hardware tests are reported as passed.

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

## Host unit tests

Run these commands from `software/host/`:

```bash
python -m pip install -r requirements.txt
python -m unittest -v
```

The current host test suite checks valid packages, image tampering, a wrong signing key, target mismatch, minimum-version rejection, truncated packages and oversized images. A GitHub Actions workflow runs the suite on relevant pushes and pull requests. GitHub Actions run #1 completed successfully. Both dependency installation and the host unit-test steps passed.

## Evidence to record

For every test, record:
- Test ID and date.
- Hardware revision and component variants.
- ESP32 and target firmware versions.
- Input package identifier and test condition.
- Expected result and observed result.
- Serial logs and relevant measurements.
- Pass / fail / blocked status.

Do not mark a test as passed until it has been performed on assembled hardware. Include power-interruption and reset-interlock testing before claiming fail-safe behaviour.
