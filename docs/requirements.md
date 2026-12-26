# BFIM System Requirements

**Revision:** 0.1  
**Status:** Draft for review  
**Date:** 25 December 2026

## 1. Purpose

This document lists requirements for the BFIM prototype in a form that can be tested. They remain draft requirements until the threat model, package format and hardware design have been approved.

## 2. System context

The PC host creates and signs a firmware package. The ESP32 receives it over USB serial, stores it in W25Q32 SPI flash, validates it, programs the ATmega328P through ISP and checks the target flash by reading it back. The target must stay in reset unless the update finishes successfully.

## 3. Functional requirements

| ID | Requirement | Verification |
|---|---|---|
| FR-001 | The host utility shall accept an ATmega firmware image and validate its size against the configured target limit. | Host unit test |
| FR-002 | The host utility shall create a deterministic package containing a manifest and firmware image. | Package test vectors |
| FR-003 | The host utility shall sign the defined package metadata and image digest using ECDSA P-256. | Signature test vectors |
| FR-004 | The host utility shall transfer the package over USB serial using a framed protocol with length and integrity checks. | Serial integration test |
| FR-005 | The ESP32 shall assert the target reset interlock before accepting an update. | Hardware measurement |
| FR-006 | The ESP32 shall reject malformed, truncated, oversized or out-of-range packages before programming. | Parser negative tests |
| FR-007 | The ESP32 shall verify the package digest and ECDSA signature using a provisioned trusted public key. | Known-valid/invalid vectors |
| FR-008 | The ESP32 shall distinguish CRC error detection from cryptographic authenticity verification. | Code review and tests |
| FR-009 | The ESP32 shall apply the approved target firmware version policy before programming. | Version-policy tests |
| FR-010 | The ESP32 shall program the target through the ATmega serial ISP protocol. | Hardware integration test |
| FR-011 | The ESP32 shall read back the programmed target flash and compare it with the accepted image. | Hardware integration test |
| FR-012 | The ESP32 shall keep target RESET asserted after any package, verification, storage, ISP or read-back failure. | Fault injection |
| FR-013 | The ESP32 shall release target RESET only after all required checks pass. | State-machine and hardware test |
| FR-014 | The user interface shall communicate idle, receiving, verifying, programming, success and failure states. | UI test |
| FR-015 | The host utility shall report transfer and device-reported result without exposing private-key material. | Host tests and log review |

## 4. Security requirements

| ID | Requirement | Verification |
|---|---|---|
| SR-001 | The ECDSA private signing key shall remain on the host and shall not be committed to the repository. | Repository secret scan and review |
| SR-002 | The ESP32 shall contain only the trusted public key needed for verification. | Firmware and provisioning review |
| SR-003 | The signature shall cover a canonical, unambiguous representation of all security-relevant manifest fields and the firmware digest. | Independent test vectors |
| SR-004 | Every length, offset and arithmetic operation used for package parsing shall be bounds-checked. | Fuzzing and boundary tests |
| SR-005 | A version counter stored only in rewritable external SPI flash shall not be represented as secure anti-rollback protection. | Design review |
| SR-006 | The threat model shall state whether physical access to ISP, target MCU replacement or boot-manager replacement is in scope. | Threat-model review |
| SR-007 | Reset safe state shall be achieved by hardware during ESP32 power-off, reset and boot, not only by software initialization. | Power/reset fault test |
| SR-008 | Security failure paths shall be fail-closed and shall not release the target. | Fault injection |

## 5. Electrical and interface requirements

| ID | Requirement | Verification |
|---|---|---|
| ER-001 | The W25Q32JV shall be powered within its datasheet supply range. | Voltage measurement |
| ER-002 | The ATmega VCC and AVCC rails shall be compatible with the selected target clock and operating conditions. | Datasheet review and measurement |
| ER-003 | ESP32 and target logic shall share a defined reference ground. | Schematic review |
| ER-004 | ESP32 strapping pins shall not be driven to invalid boot states by attached peripherals during reset. | Schematic review and boot test |
| ER-005 | The ISP SCK frequency shall be compatible with the target clock during serial programming. | ISP test |
| ER-006 | Each indicator LED shall have a current-limiting resistor. | Schematic review |
| ER-007 | The buzzer shall be driven within GPIO and transistor current limits. | Calculation and measurement |

## 6. Initial performance requirements

Values are TBD until they have been measured and approved.

- Maximum target image size: proposed 32,768 bytes, subject to target boot-section/fuse policy.
- Serial baud rate: TBD after reliable link tests.
- Maximum package transfer time: TBD.
- Verification time: TBD.
- Programming time: TBD.
- Operating temperature and supply range: TBD for prototype.

## 7. Acceptance criteria

The prototype can be accepted for demonstration only after the applicable functional and security tests have recorded results, the hardware reset interlock has been measured in all required power states, and known limitations have been documented. This does not imply production security certification.
