# BFIM — Bootloader and Firmware Integrity Manager

BFIM is a hardware security gateway prototype for checking firmware packages and controlling how a microcontroller is programmed.

> **Project status: design and host-software baseline.** The ESP32 firmware is still a fail-closed scaffold. The electrical design is preliminary, and the assembled hardware has not been validated. BFIM acts as an external programming gate. It is not an immutable secure-boot root inside the ATmega328P.

## System overview

BFIM receives a firmware package from a PC and stores it in external SPI flash. It checks the package structure and integrity, verifies the ECDSA P-256 signature, applies the supported version policy, and then programs the ATmega328P through ISP. After programming, it reads the image back. The target RESET signal is released only when the required checks pass.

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
2. Receive the BFTR package and stage it within the defined size limit.
3. Check the package structure, target identifier, image length and exact total length.
4. Check CRC-32 for accidental corruption and calculate SHA-256 again.
5. Verify the ECDSA P-256 signature with the trusted public key.
6. Apply the supported version policy.
7. Program the target through ISP.
8. Read the target image back and compare it with the approved image.
9. Release RESET only after all required checks pass. If any step fails, keep the target in reset.

## Security boundaries

- CRC-32 detects accidental errors. It does not authenticate firmware.
- SHA-256 produces a digest. It is not a signature.
- ECDSA P-256 authenticates the defined package bytes against the provisioned public key.
- Keep the private signing key on the host. Never commit it to this repository.
- A version floor stored only in rewritable W25Q32 flash does not provide secure anti-rollback.
- Direct ISP access can bypass BFIM unless the target programming interface is physically controlled.
- The hardware reset interlock must hold RESET asserted when the ESP32 is unpowered, resetting or booting.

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
- User-reported adapter: 5 V DC, 1 A, barrel connector. User plans to cut the connector and solder male headers. Polarity, output voltage under load and cable identification must be measured before use.

These assignments do not authorize wiring. Check the exact module pin labels and voltage ratings, review the schematic, and validate the reset and power design before connecting hardware.

## Host software

See [software/host/README.md](software/host/README.md). The initial Python utility supports P-256 development key generation, BFIM package creation, inspection and verification, plus BFTR upload. Seven host unit tests passed in GitHub Actions run #1 (run ID 51712442520). This is evidence from the host side only. It does not confirm ESP32 interoperability or hardware operation.

## Current blockers

1. ATmega328P-PU DIP-28 and W25Q32 breakout have not been purchased.
2. The exact OLED module rating and buzzer/transistor characteristics need confirmation.
3. The power rails and hardware-default reset interlock need schematic review and measurement.
4. Protected monotonic anti-rollback storage is still a blocking security decision.
5. The ESP32 flash driver, BFTR receiver, cryptographic verifier, ISP programmer and read-back implementation are still outstanding.
6. End-to-end hardware tests, a PCB and an enclosure have not been completed.

## License

No license has been selected. All rights are reserved by default until a license is explicitly added.
