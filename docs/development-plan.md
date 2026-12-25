# BFIM Master Development Plan

**Project:** Bootloader and Firmware Integrity Manager (BFIM)  
**Plan revision:** 1.0  
**Prepared:** 25 December 2026  
**Status:** Active plan — Gate 0 partially complete; host reference implementation and protocol baseline added  
**Repository:** https://github.com/dharshan2336/BFIM

## Mission

Build a reproducible hardware security gateway that receives an ATmega328P firmware package from a PC, validates the package and its signature, applies a version policy, programs the target over ISP, reads the programmed image back, and releases the target from reset only when all required checks pass.

This is a prototype engineering project. No circuit, firmware, security property or test is considered validated until supporting evidence is recorded.

## Scope and deliverables

### Included
- ESP32-WROOM-32 / ESP32 DevKit V1 boot manager.
- ATmega328P-PU DIP-28 as the initial target MCU.
- W25Q32JV external SPI flash for staged package storage.
- SSD1306 I²C OLED, status LEDs, push-button and buzzer.
- PC host utility for firmware packaging, signing and serial transfer.
- SHA-256, ECDSA P-256 signature verification, CRC-32 error detection, version policy and target read-back.
- KiCad source, BOM, assembly guide, host software, firmware, tests and release documentation.

### Excluded until separately approved
- Wireless update transport.
- Cloud service or remote key management.
- Production certification or claims of tamper resistance.
- Production PCB fabrication before schematic and prototype gates pass.
- Any additional security IC or replacement target MCU before component/architecture approval.

## Workstreams and gates

### Gate 0 — Requirements and architecture baseline

**Checkpoint:** Package v1 and BFTR framing are now defined in `docs/package-format-and-transport.md`; the Python host reference utility is in `software/host/`. ADR-003 is accepted as the prototype format baseline. Cross-platform test vectors and ESP32 interoperability remain open.

**Outputs**
- docs/requirements.md
- docs/architecture-decisions.md
- docs/development-plan.md
- Frozen threat model, interfaces, package format and test acceptance criteria.

**Tasks**
- Confirm exact ESP32 board/module and silicon revision.
- Confirm exact ATmega328P-PU part and target clock/fuse policy.
- Confirm exact W25Q32JV package/voltage.
- Define attacker capabilities and physical-access assumptions.
- Define signed package bytes, manifest, serial framing and recovery behaviour.
- Resolve secure anti-rollback storage strategy before making a security claim.

**Exit criteria**
- Requirements are uniquely identified and testable.
- Every unresolved security-critical decision has an owner and blocking status.
- Package format has deterministic serialization and test vectors.

### Gate 1 — Hardware schematic and breadboard prototype

**Outputs**
- hardware/schematic/BFIM.kicad_sch
- hardware/bom.csv
- hardware/pin-connection-table.md
- hardware/assembly-guide.md
- Schematic PDF and annotated images.

**Tasks**
- Validate ESP32 GPIO availability and strapping states.
- Design a reset interlock that is asserted by default through ESP32 reset, boot and power loss.
- Review 3.3 V and 5 V power domains, regulator current, decoupling and grounding.
- Verify W25Q32 pinout, pull-ups and SPI electrical limits.
- Verify ATmega VCC/AVCC, RESET, ISP pins, clock fuses and ISP SCK rate.
- Review LED and buzzer driver currents and transistor pinout.
- Run KiCad ERC and perform independent schematic review.

**Exit criteria**
- No unresolved electrical-rule errors.
- Reset interlock safe state is demonstrated by measurement.
- Power rails are measured under idle and peak load.
- Flash and target can be reliably identified and accessed.

### Gate 2 — ESP32 boot-manager firmware

**Checkpoint:** A fail-closed Arduino firmware scaffold exists at `firmware/esp32/bfim_esp32.ino`. It is not a complete receiver/programmer and has not been compiled or hardware-tested. Flash, protocol, cryptographic verification, ISP and result-reporting tasks remain open.

**Outputs**
- firmware/esp32_boot_manager/ buildable source project.
- Reproducible build instructions and pinned dependencies.
- Unit tests for parser, bounds checks and cryptographic validation.

**Implementation sequence**
1. Board bring-up, serial logging and watchdog/error handling.
2. OLED, LEDs, button and buzzer drivers.
3. W25Q32 JEDEC ID, read, erase, write and read-back test.
4. Bounded package receiver and parser.
5. CRC-32 and SHA-256 verification.
6. ECDSA P-256 signature verification against a provisioned public key.
7. Version-policy interface backed by the approved protected storage design.
8. ATmega ISP enter-programming, chip signature read, page erase/write and read-back.
9. Reset state machine and fail-closed handling.
10. End-to-end integration.

**Exit criteria**
- Firmware builds reproducibly.
- Flash operations pass read/write/erase tests.
- Known-valid and known-invalid cryptographic test vectors behave correctly.
- ISP can read the target signature and program a known test image.
- Target RESET is released only on an explicit success path.

### Gate 3 — PC host application

**Checkpoint:** A Python host reference utility exists at `software/host/bfim_host.py`, with package creation, key generation, verification, inspection and BFTR upload commands. Seven host unit tests passed in GitHub Actions run #1 (run ID 51712442520). This is host-side evidence only; serial interoperability is pending the ESP32 receiver.

**Outputs**
- software/host_tool/ source package.
- requirements.txt and installation guide.
- CLI first; GUI only after protocol and CLI stabilize.

**Modules**
- Firmware input validation.
- Deterministic package builder.
- ECDSA P-256 signing with private key kept outside the repository.
- Serial framing, transfer, retry, timeout and status handling.
- Package inspection and verification utilities.
- Logs and exportable operation report.

**Exit criteria**
- Host-generated test vectors match ESP32 verification.
- Serial transfer handles truncation, timeout and retransmission.
- No private key or secret is written to logs or committed.

### Gate 4 — Security integration

**Outputs**
- docs/threat-model.md
- docs/key-management.md
- docs/package-format.md
- Security test vectors and provisioning procedure.

**Tasks**
- Define trust boundaries and physical-access assumptions.
- Freeze public-key provisioning and key rotation/recovery policy.
- Implement protected anti-rollback state only after selecting and validating the storage mechanism.
- Define what direct ISP access, target replacement, flash replacement and ESP32 replacement mean to the threat model.
- Validate fail-closed behaviour for every security and hardware error.

**Exit criteria**
- Security claims are explicitly scoped to the tested threat model.
- No rollback claim depends solely on rewritable external SPI flash.
- Key handling and provisioning procedure are documented and tested.

### Gate 5 — Verification and hardware validation

**Outputs**
- tests/test-cases.csv
- tests/test-results.md
- tests/test-logs/
- Test fixture firmware and automated test scripts.

**Required tests**
- Valid signed package accepted.
- Corrupted firmware rejected.
- Invalid signature / wrong public key rejected.
- Malformed, truncated and oversized package rejected safely.
- Wrong target identifier rejected.
- Old version rejected by protected policy.
- External flash read/write/erase error blocks programming.
- ISP communication and programming failure keep target reset asserted.
- Read-back mismatch keeps target reset asserted.
- Reset and power loss at each update stage preserve safe behaviour.
- Direct programming bypass and physical replacement assumptions are tested or documented as out of scope.

**Exit criteria**
- Every test has expected and observed results, logs and a pass/fail/blocked state.
- No test is marked passed without hardware evidence.
- Known limitations and residual risks are documented.

### Gate 6 — PCB, enclosure and release

**Outputs**
- hardware/pcb/BFIM.kicad_pcb, Gerbers, drill files and BOM.
- mechanical/ native CAD and neutral exports.
- docs/user-manual.md, docs/troubleshooting.md, CHANGELOG.md.
- Tagged prototype release with build artifacts and test summary.

**Exit criteria**
- PCB DRC passes and fabrication outputs are reviewed.
- Enclosure fit is checked against the physical board and connectors.
- Assembly, programming, update and recovery procedures are reproducible.
- Release notes distinguish verified functionality from planned features.

## Cross-cutting engineering rules

1. Keep the host signing private key outside Git and outside the ESP32.
2. Commit source and reproducible build configuration; avoid committing generated binaries unless they are intentional release artifacts.
3. Use fixed-size buffers and validate all lengths, offsets and integer operations before memory access.
4. Treat CRC as accidental-error detection only; authenticity comes from signature verification.
5. Never release target RESET from a generic cleanup/error handler.
6. Make reset safe state a hardware property, not only a firmware convention.
7. Use a state machine with explicit failure states and auditable logs.
8. Keep security claims proportional to the implemented and tested threat model.
9. Record exact board revisions, chip markings, toolchain versions and test conditions.
10. Do not mark a milestone complete until its exit criteria have evidence.

## Immediate next actions

1. Confirm the exact physical ESP32 board/module and ATmega target part.
2. Confirm whether the W25Q32JV is a bare 8-pin IC or a breakout module.
3. Review the proposed GPIO map; GPIO12 must not be used for the buzzer on the classic ESP32-WROOM-32 design because it is a boot-strapping pin associated with flash supply voltage.
4. Define a hardware-default target reset interlock.
5. Freeze package format and serial framing before implementing host/ESP32 protocol code.
6. Complete the Gate 0 requirements and architecture records before schematic capture.

## Project status

| Gate | Status |
|---|---|
| Gate 0 — Requirements and architecture | Partially complete — package/protocol baseline defined; threat model and anti-rollback open |
| Gate 1 — Hardware design | Not started |
| Gate 2 — ESP32 firmware | Scaffold committed; implementation and build unverified |
| Gate 3 — Host application | Python reference utility committed; tests not yet run and serial interoperability pending |
| Gate 4 — Security integration | Not started |
| Gate 5 — Hardware validation | Not started |
| Gate 6 — Product release | Not started |


## Project checkpoint — 25 December 2026

**Current status:** Design/documentation baseline established; project is not a completed or hardware-validated prototype.

The user confirmed that all components are available except the ATmega328P-PU DIP-28 and W25Q32 32-Mbit / 4-MB SPI flash breakout, both not yet purchased. Gate 0 remains partially complete; Gate 1 through Gate 6 remain incomplete as detailed in [docs/completion-record.md](completion-record.md).

The current hardware proposal is maintained in [hardware/hardware-design-baseline.md](../hardware/hardware-design-baseline.md). Do not wire from older GPIO tables in historical notes. Current proposed mapping excludes GPIO12, assigns W25Q32 CS to GPIO17 and buzzer control to GPIO16, and reserves GPIO35 as ISP MISO. This remains a proposed pin allocation, not a validated schematic.

The host reference utility and seven host CI tests are complete. No ESP32 firmware build, physical hardware test, cross-platform cryptographic test vector, reset-interlock measurement, PCB validation or release is claimed as complete. Update each gate only when its exit criteria have recorded evidence.
