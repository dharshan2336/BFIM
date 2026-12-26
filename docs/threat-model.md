# BFIM Threat Model

**ID:** BFIM-THREAT-001  
**Revision:** 0.1  
**Status:** Initial prototype threat model; review is required before making security claims.

## 1. Security objective

BFIM is intended to stop the ESP32-controlled update path from programming the ATmega328P with firmware that is corrupted or not authorized by the configured signing key. The target should remain in reset until package validation, programming and read-back verification have all succeeded.

## 2. Assets

- Integrity of firmware accepted through the BFIM update path.
- Integrity and authenticity of package metadata.
- Host-side ECDSA P-256 signing private key.
- ESP32 trust anchor (embedded verification public key).
- Target MCU contents during and after an update.
- Reset-interlock state and update state-machine integrity.
- Any future protected monotonic firmware-version state.

## 3. Adversary capabilities considered

The initial prototype considers an attacker who can:
- Send arbitrary, malformed, truncated or oversized package bytes over the host serial interface.
- Modify or replay a previously captured package.
- Corrupt bytes in transit or in external staging flash.
- Supply a package signed by an unrelated key.
- Interrupt power or reset the ESP32 during transfer/programming.
- Replace or rewrite data stored in the external W25Q32 flash.

## 4. Explicitly out of scope / not yet defended

The current architecture does not yet establish protection against:
- An attacker with physical access who can connect directly to ATmega ISP and bypass BFIM.
- Replacement, reprogramming or invasive modification of the ESP32 boot manager.
- Extraction or misuse of the signing private key from a compromised host.
- Fault injection, side-channel analysis or invasive chip attacks.
- Denial of service, package starvation or repeated update interruption.
- Rollback by an attacker who can rewrite all version state stored only in W25Q32.
- Compromise of the development workstation or its build toolchain.

Keep these exclusions visible in project claims and demonstration material.

## 5. Trust boundaries

1. **Host to ESP32 serial:** treat all input as untrusted. Parse bounded frames and validate CRC, offsets, sequence and exact package length.
2. **External W25Q32 staging flash:** this is mutable storage. Re-read and verify its contents before programming; do not treat its version field as trusted state.
3. **ESP32 verifier:** this is the trust boundary that contains the public key and update state machine. Secure boot/flash encryption on the ESP32 have not yet been configured or evaluated.
4. **ESP32 to ATmega ISP:** this is the privileged programming path. Hardware reset interlock and physical access control are required.
5. **Host private key:** this is the most valuable signing secret. Keep it out of source control and out of ESP32 firmware.

## 6. Required controls

- Fixed package v1 format and strict length/target/version bounds.
- SHA-256 and ECDSA P-256 verification over the defined canonical bytes.
- CRC-32 used only to detect accidental corruption.
- Fail-closed target reset interlock with a hardware-default asserted state.
- Re-read staging storage and verify it before any ISP erase/program operation.
- Read back target flash and compare it with the approved image.
- Protected monotonic version state before claiming adversarial anti-rollback.
- Explicit update states and failure handling; no reset release from generic cleanup/error paths.
- Host private-key protection and separate development/production key policy.

## 7. Security acceptance tests

- Change image and header bytes; the package must be rejected.
- Use an invalid signature or unknown signer; reject the package.
- Use the wrong target, unsupported format, invalid lengths or trailing bytes; reject the package.
- Replay an older version; reject it only when trusted monotonic state exists.
- If storage read-back does not match, block programming.
- If ISP programming fails or target read-back does not match, keep target RESET asserted.
- Interrupt power or reset the ESP32 at each update stage; the safe reset state must remain.
- Check that a serial ACK is not treated as cryptographic acceptance or update success.

## 8. Current assessment

The host package utility implements the package structure and host-side ECDSA signing/verification. The ESP32 receiver and verifier have not yet been implemented. The reset interlock is still a candidate concept and has not been measured. There is no evidence for an end-to-end security claim at this stage. BFIM is an external update gate, not an immutable secure-boot root inside the ATmega328P.
