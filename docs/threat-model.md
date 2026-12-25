# BFIM Threat Model

**ID:** BFIM-THREAT-001  
**Revision:** 0.1  
**Status:** Initial prototype threat model; requires review before security claims.

## 1. Security objective

BFIM is intended to prevent the ESP32-controlled update path from programming the ATmega328P with a firmware image that is corrupted or not authorized by the configured signing key. The target should remain in reset unless package validation, programming and read-back verification all succeed.

## 2. Assets

- Integrity of the firmware image accepted by the BFIM update path.
- Integrity and authenticity of package metadata.
- Host-side ECDSA P-256 signing private key.
- ESP32 trust anchor (embedded verification public key).
- Target MCU contents during and after update.
- Reset-interlock state and update state-machine integrity.
- Any future protected monotonic firmware-version state.

## 3. Adversary capabilities considered

The initial prototype considers an attacker who can:
- Supply arbitrary, malformed, truncated or oversized package bytes over the host serial interface.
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

These exclusions must remain visible in project claims and demonstration material.

## 5. Trust boundaries

1. **Host to ESP32 serial:** untrusted input. Parse bounded frames, validate CRC, offsets, sequence and exact package length.
2. **External W25Q32 staging flash:** untrusted mutable storage. Re-read and verify staged content before programming; never treat its version field as trusted state.
3. **ESP32 verifier:** trust boundary containing the public key and update state machine. Secure boot/flash encryption on the ESP32 are not yet configured or evaluated.
4. **ESP32 to ATmega ISP:** privileged programming path. Hardware reset interlock and physical access control are required.
5. **Host private key:** highest-value signing secret. Keep it out of source control and out of ESP32 firmware.

## 6. Required controls

- Fixed package v1 format and strict length/target/version bounds.
- SHA-256 and ECDSA P-256 verification over the defined canonical bytes.
- CRC-32 only as an accidental-corruption check.
- Fail-closed target reset interlock with a hardware-default asserted state.
- Re-read staging storage and verify before any ISP erase/program operation.
- Read back target flash and compare with the approved image.
- Protected monotonic version state before claiming adversarial anti-rollback.
- Explicit update states and failure handling; no reset release from generic cleanup/error paths.
- Host private-key protection and separate development/production key policy.

## 7. Security acceptance tests

- Corrupt image and header bytes; reject.
- Invalid signature and unknown signer; reject.
- Wrong target, unsupported format, invalid lengths and trailing bytes; reject.
- Replayed/older version; reject only when trusted monotonic state exists.
- Storage read-back mismatch; block programming.
- ISP failure or target read-back mismatch; keep target reset asserted.
- Power interruption and ESP32 reset at each update stage; safe reset state must persist.
- Verify that serial ACK is not interpreted as cryptographic acceptance or update success.

## 8. Current assessment

The host package utility implements package structure and host-side ECDSA signing/verification. The ESP32 receiver and verifier are not yet implemented. The reset interlock is only a candidate concept and is not measured. No end-to-end security claim is currently justified. BFIM is an external update gate, not an immutable secure-boot root inside the ATmega328P.
