# BFIM — Bootloader and Firmware Integrity Manager

A hardware security gateway for firmware verification and controlled microcontroller programming.

> **Status: Design-stage prototype.** The architecture, pin map and electrical interfaces are preliminary. Firmware has not yet been compiled or hardware-validated. Do not treat this repository as a production-ready secure bootloader.

## Project overview

BFIM is designed to receive firmware from a PC, validate its integrity and authenticity, enforce a firmware-version policy, and program an ATmega328P target through ISP only after successful verification.

### Main hardware

- **ESP32 DevKit V1 / ESP32-WROOM-32:** package receiver, security verifier, ISP programmer and target reset controller.
- **ATmega328P-PU (DIP-28):** protected target MCU.
- **Winbond W25Q32JV (32 Mbit / 4 MB):** external SPI flash for package storage.
- **SSD1306 128×64 OLED:** local status interface.
- **PC host tool:** builds, packages, signs and transfers firmware over USB serial.

## Verification and update flow

1. Receive the package over USB serial while holding the target in reset.
2. Validate manifest structure, image length and address bounds.
3. Check CRC-32 for accidental corruption.
4. Compute SHA-256 and verify the ECDSA P-256 signature against a trusted public key embedded in the ESP32.
5. Enforce the firmware-version policy.
6. Program the ATmega328P through ISP.
7. Read back the programmed image and compare it with the approved image.
8. Release target RESET only after all checks succeed. On any failure, remain fail-closed.

**Security note:** CRC-32 is not authentication. The signature provides authenticity. Keep the signing private key on the host; embed only the public key in the ESP32. A rollback counter stored only in rewritable external SPI flash is not a strong anti-rollback mechanism.

## Development roadmap

- [Master development plan](docs/development-plan.md)
- [System requirements](docs/requirements.md)
- [Architecture decision records](docs/architecture-decisions.md)

The project is being developed through gated milestones. Requirements, schematic, firmware, host software and security tests must be reviewed and evidenced before a prototype release.

## Repository structure

- [Technical specification](docs/BFIM-Technical-Documentation.md)
- [Hardware design baseline — ESP32-WROOM-32](hardware/hardware-design-baseline.md)
- [Hardware design notes](hardware/README.md)
- [Firmware security architecture](firmware/README.md)
- [Host software plan](software/README.md)
- [Verification plan](tests/README.md)
- [Package format and serial protocol](docs/package-format-and-transport.md)
- [Threat model](docs/threat-model.md)
- [Signing key management](docs/key-management.md)
- [Update state machine](docs/update-state-machine.md)
- [Host utility source and usage](software/host/README.md)
- [ESP32 firmware scaffold](firmware/esp32/bfim_esp32.ino)

## Important electrical constraints

- Intended logic/supply voltage is 3.3 V for ESP32, W25Q32 and ATmega328P. Do not apply 5 V to W25Q32 or ATmega VCC/AVCC.
- GPIO35 is input-only and is proposed for ISP MISO.
- The target RESET circuit must default to asserted during ESP32 reset, boot and power loss.
- Check ESP32 boot-strapping constraints, exact board pinout, ATmega fuse/clock settings and all component datasheets before assembly.
- Concept illustrations are not validated schematics or PCB layouts.

## Development status

This repository currently contains design documentation and implementation plans. No test is marked passed until executed on hardware with evidence.

## License

No license has been selected. All rights reserved by default until a license is explicitly added.


## Project records

- [BFIM completion record](docs/completion-record.md) — current completed work, gate status, blockers and evidence required for full prototype completion.
