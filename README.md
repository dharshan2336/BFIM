# BFIM — Bootloader and Firmware Integrity Manager

A hardware security gateway prototype for firmware package verification and controlled microcontroller programming.

> **Project status: design and host-software baseline.** The ESP32 firmware is a fail-closed scaffold, the electrical design is preliminary, and no assembled-hardware validation is claimed. BFIM is an external programming gate, not an immutable secure-boot root inside the ATmega328P.

## System overview

BFIM receives a firmware package from a PC, stages it in external SPI flash, checks package structure and integrity, verifies an ECDSA P-256 signature, applies the supported version policy, programs an ATmega328P through ISP, reads the programmed image back, and authorizes target RESET release only after successful verification.

![BFIM system architecture](docs/images/bfim-system-architecture.svg)

### Main hardware

- **Boot manager:** ESP32 DevKit V1 / ESP32-WROOM-32.
- **Target MCU:** ATmega328P-PU DIP-28 (selected; not yet purchased).
- **Package storage:** Winbond W25Q32JV 32-Mbit / 4-MB SPI NOR breakout (selected; not yet purchased).
- **User interface:** SSD1306 128×64 I²C OLED, LEDs, push-button and 5-V active buzzer.
- **Host:** Python utility for package creation, signing, inspection, verification and BFTR serial transfer.

## Update sequence

![BFIM update sequence](docs/images/bfim-update-sequence.svg)

1. Assert the target reset interlock.
2. Receive and stage a bounded BFTR package.
3. Validate package structure, target identifier, image length and exact total length.
4. Check CRC-32 for accidental corruption and recompute SHA-256.
5. Verify ECDSA P-256 using the trusted public key.
6. Apply the explicitly supported version policy.
7. Program the target over ISP.
8. Read back and compare the target image.
9. Authorize RESET release only after all required checks succeed. Any failure remains fail-closed.

## Security boundaries

- CRC-32 is error detection, not authentication.
- SHA-256 is a digest, not a signature.
- ECDSA P-256 authenticates the defined package bytes relative to the provisioned public key.
- The private signing key remains on the host and must never be committed.
- A version floor stored only in rewritable W25Q32 flash is not secure anti-rollback.
- Direct ISP access can bypass BFIM unless the target programming interface is physically controlled.
- The hardware reset interlock must default to asserted even when the ESP32 is unpowered, resetting or booting.

## Repository map

| Path | Purpose |
|---|---|
| `docs/` | Requirements, architecture, protocol, threat model, key management, state machine, technical specification and project records |
| `docs/images/` | Version-controlled SVG engineering diagrams |
| `hardware/` | Proposed pin allocation, power design notes and module inspection checklist |
| `firmware/` | ESP32 firmware architecture and fail-closed scaffold |
| `software/host/` | Python host utility, dependencies and host unit tests |
| `tests/` | Verification plan and evidence requirements |
| `.github/workflows/` | Host unit-test CI |

## Documentation index

- [Technical documentation](docs/BFIM-Technical-Documentation.md)
- [Master development plan](docs/development-plan.md)
- [System requirements](docs/requirements.md)
- [Architecture decision records](docs/architecture-decisions.md)
- [Completion record and gate status](docs/completion-record.md)
- [Package format and BFTR transport](docs/package-format-and-transport.md)
- [Threat model](docs/threat-model.md)
- [Signing key management](docs/key-management.md)
- [Update state machine](docs/update-state-machine.md)
- [Bring-up and assembly plan](docs/bring-up-and-assembly-plan.md)
- [Test report template](docs/test-report-template.md)
- [Release checklist](docs/release-checklist.md)
- [Engineering diagrams](docs/images/README.md)
- [Hardware design baseline](hardware/hardware-design-baseline.md)
- [W25Q32 breakout inspection](hardware/w25q32-breakout-inspection.md)
- [Host utility guide](software/host/README.md)
- [Verification plan](tests/README.md)

## Current engineering baseline

- Proposed flash interface: GPIO18 SCK, GPIO19 MISO, GPIO23 MOSI, GPIO17 CS.
- Proposed OLED interface: GPIO21 SDA, GPIO22 SCL.
- Proposed ISP interface: GPIO13 MOSI, GPIO35 MISO (input-only), GPIO14 SCK.
- Proposed reset-control request: GPIO4; hardware interlock circuit remains unvalidated.
- Proposed status outputs: GPIO25, GPIO26, GPIO27, GPIO33 LEDs; GPIO16 buzzer driver; GPIO32 active-low button.
- GPIO12 is excluded from the design.
- User-reported adapter: 5 V DC, 1 A, barrel connector. User intends to cut the connector and solder male headers; polarity, output voltage under load and cable identification must be measured before use.

These assignments are **not wiring authorization**. Inspect exact module pin labels and voltage ratings, review the schematic, and validate the reset and power design before connecting hardware.

## Host software

See [software/host/README.md](software/host/README.md). The initial Python utility implements P-256 development key generation, BFIM package creation/inspection/verification and BFTR upload. Seven host unit tests passed in GitHub Actions run #1 (run ID 51712442520). This is host-side evidence only; it does not prove ESP32 interoperability or hardware operation.

## Current blockers

1. ATmega328P-PU DIP-28 and W25Q32 breakout are not yet purchased.
2. Exact OLED module rating and buzzer/transistor characteristics need confirmation.
3. Power rails and hardware-default reset interlock need schematic review and measurement.
4. Protected monotonic anti-rollback storage remains a blocking security decision.
5. ESP32 flash driver, BFTR receiver, cryptographic verifier, ISP programmer and read-back implementation remain outstanding.
6. No end-to-end hardware tests, PCB or enclosure are complete.

## License

No license has been selected. All rights reserved by default until a license is explicitly added.
