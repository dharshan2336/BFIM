# Threat model for the previous BFIM prototype

**ID:** BFIM-THREAT-001  
**Revision:** 0.1  
**Status:** Historical threat model for the ESP32-to-ATmega design. A separate threat model is required for the STM32 Project 07 bootloader.

## 1. Previous security objective

The earlier design aimed to stop the ESP32-controlled update path from programming the ATmega328P with corrupted or incorrectly signed firmware. The target was intended to remain in reset until package validation, programming and read-back checks succeeded.

## 2. Assets in the previous design

- Firmware accepted through the ESP32 update path.
- Package metadata and the host ECDSA P-256 private key.
- Public key stored by the ESP32 verifier.
- ATmega contents during and after programming.
- Reset-interlock and update-state logic.
- Any future protected firmware-version state.

## 3. Threats considered

The old prototype considered malformed or oversized serial packages, replayed packages, corrupted staging data, packages signed by another key, and power loss during transfer or programming.

## 4. Threats not covered by the old design

The earlier design did not establish protection against direct ISP access, replacement or reprogramming of the ESP32, theft of the host signing key, fault injection, side-channel attacks, denial of service, or rollback using version data stored only in rewritable W25Q32 flash.

## 5. Previous trust boundaries

1. Host-to-ESP32 serial data was treated as untrusted.
2. W25Q32 staging storage was mutable and had to be read back before programming.
3. The ESP32 verifier held the public key and update state.
4. The ESP32-to-ATmega ISP connection was the privileged programming path.
5. The host private key had to remain outside source control.

## 6. Controls proposed for the old prototype

The earlier design called for strict package bounds, SHA-256 and ECDSA verification, CRC-32 for accidental corruption, a reset interlock, staging read-back, target read-back, protected version state and separate development/production keys.

The ESP32 receiver and verifier were not completed. The reset interlock was a design concept and had not been electrically validated.

## 7. Current STM32 project

Write a new threat model after the STM32 boot flow, update transport, Flash layout and authenticity requirements have been agreed. The old threat list and controls must not be presented as tested STM32 protections.
