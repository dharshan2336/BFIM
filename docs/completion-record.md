# BFIM Completion Record

**Record date:** 25 December 2026  
**Project:** Bootloader and Firmware Integrity Manager (BFIM)  
**Repository:** https://github.com/dharshan2336/BFIM  
**Overall status:** **In progress — design/documentation baseline established; hardware implementation and validation incomplete.**

## 1. Executive status

The BFIM project has an established prototype architecture, draft requirements, architecture decision records, a preliminary ESP32 pin allocation, a hardware bring-up plan, software responsibilities and a planned verification matrix.

This is a completion record for work documented to date. It is **not** a declaration that the complete BFIM product is finished, that the firmware builds, or that the circuit has been assembled or tested.

The user confirms that all project components are available except:
- **Not purchased:** ATmega328P-PU, DIP-28 target MCU.
- **Not purchased:** W25Q32, 32-Mbit / 4-MB SPI flash breakout module.

The physical ISP target and external flash therefore cannot yet be brought up or validated.

## 2. Confirmed project configuration

| Area | Current baseline | Status |
|---|---|---|
| Boot manager | ESP32 DevKit V1 with ESP32-WROOM-32 | User-confirmed board |
| Target MCU | ATmega328P-PU, DIP-28 | Selected; not purchased |
| External storage | W25Q32 32-Mbit / 4-MB SPI flash breakout | Selected; not purchased |
| Display | SSD1306 128×64 I²C | User reports available; exact module electrical details to verify |
| Alert | 5-V active buzzer with NPN low-side driver | Project baseline; exact load current and transistor details to verify |
| Indicators and input | LEDs and push-button | Project baseline; exact inventory/ratings to verify |
| Host | PC utility over USB serial | Planned; not implemented |
| Authentication | ECDSA P-256 with host-held private key and ESP32-held public key | Proposed; test vectors and key provisioning not implemented |
| Digest | SHA-256 | Proposed; implementation not tested |
| Error detection | CRC-32 | Proposed for accidental corruption only |
| Target programming | ATmega ISP, followed by read-back comparison | Planned; hardware test blocked |
| Anti-rollback | Protected monotonic version state required for a security claim | Blocking architecture decision |

## 3. Work completed as design/documentation and initial software implementation

The following repository artifacts exist and provide the current design baseline:

| Artifact | Recorded status |
|---|---|
| `README.md` | Project overview and security caveats documented |
| `docs/BFIM-Technical-Documentation.md` | Technical overview documented |
| `docs/development-plan.md` | Gated development plan documented |
| `docs/requirements.md` | Draft functional, security and electrical requirements documented |
| `docs/architecture-decisions.md` | Architecture decision records and open decisions documented |
| `hardware/hardware-design-baseline.md` | Preliminary ESP32 pin map, target interface concept and bring-up sequence documented |
| `hardware/w25q32-breakout-inspection.md` | Flash breakout inspection and safe identification checklist documented |
| `firmware/README.md` | Firmware responsibilities and security rules documented and aligned to package v1 |
| `firmware/esp32/bfim_esp32.ino` | Fail-closed Arduino scaffold committed; not a complete receiver/programmer and not compiled |
| `software/host/bfim_host.py` | Host reference implementation for P-256 key generation, package creation, package verification, inspection and BFTR upload |
| `software/host/test_bfim_host.py` | Seven host unit tests executed successfully in GitHub Actions run #1 (2026-12-25; run ID 51712442520) |
| `docs/package-format-and-transport.md` | Package v1 and BFTR framing specified; host/ESP32 interoperability pending |
| `docs/threat-model.md` | Initial prototype threat model documented |
| `docs/key-management.md` | Development key handling and production key open decisions documented |
| `docs/update-state-machine.md` | Fail-closed update state machine specified |
| `.github/workflows/host-tests.yml` | CI workflow added to run host unit tests on relevant pushes and pull requests |
| `software/README.md` | Host software modules, dependencies and key-handling requirements documented |
| `tests/README.md` | Planned verification cases and evidence requirements documented |

The ESP32 GPIO proposal in the current hardware baseline uses GPIO17 for flash CS and GPIO16 for buzzer control. GPIO12 is excluded. GPIO35 is reserved as input-only ISP MISO. These are proposed assignments, not a validated schematic or wiring instruction. Older GPIO tables in historical notes may be stale; use the current hardware baseline as the proposal reference.

## 4. Gate-by-gate completion state

| Gate | Work package | Status | Evidence / exit condition |
|---|---|---|---|
| Gate 0 | Requirements and architecture | **Partially complete** | Draft requirements, initial threat model, key-management guidance, state machine, package v1 and BFTR framing exist. Cross-platform vectors, final threat review, protected anti-rollback and key provisioning remain open. |
| Gate 1 | Hardware schematic and breadboard | **Not complete** | No final KiCad schematic, reviewed BOM, safe reset circuit measurement or validated power rails. |
| Gate 2 | ESP32 boot-manager firmware | **Scaffold committed; implementation incomplete** | Fail-closed Arduino scaffold exists. Flash driver, BFTR receiver, cryptographic verifier, ISP programmer, read-back and reproducible build remain unimplemented/unverified. |
| Gate 3 | PC host application | **Host baseline implemented; CI tests pass** | Seven host unit tests passed in GitHub Actions run #1. ESP32 serial interoperability and device response semantics remain unverified. |
| Gate 4 | Security integration | **Not complete** | Cryptographic choices are proposed; canonical signed format, threat model, protected rollback and provisioning remain unresolved. |
| Gate 5 | Verification and validation | **Not started** | Test cases are planned; no pass results or hardware logs recorded. |
| Gate 6 | PCB, enclosure and release | **Not started** | No reviewed PCB, fabrication package, enclosure validation or release candidate. |

## 5. Blocking decisions and dependencies

1. Purchase the exact ATmega328P-PU DIP-28 and record its package marking and provenance. On receipt, inspect whether it is new/blank or previously programmed; read signature and fuses before changing them.
2. Purchase the W25Q32 32-Mbit / 4-MB breakout. On receipt, inspect both sides, header labels, flash marking, regulator, level shifting and pull-ups. Confirm the board's VCC input rating before powering it.
3. Confirm the exact OLED module supply and I²C pull-up voltage.
4. Record the exact buzzer part number/current and the actual NPN transistor manufacturer/package pinout.
5. Select the ATmega target voltage, clock and fuse policy together. The internal RC oscillator is a candidate, not a frozen setting. Select ISP SCK based on the actual target clock.
6. Redesign and independently review the hardware-default reset interlock. Demonstrate safe RESET behaviour during ESP32 unpowered, reset, boot, firmware crash and power sequencing.
7. Complete 3.3-V/5-V power-domain and regulator-current calculations, including ESP32 peak current and peripheral loads.
8. Freeze a canonical package manifest, signature coverage/encoding, serial framing, maximum image size and recovery behaviour.
9. Decide how anti-rollback state is protected. A version value stored only in rewritable W25Q32 flash is not secure anti-rollback.
10. Implement host and ESP32 software, then compile, test, integrate and record actual evidence.

## 6. Safety and security constraints

- Do not wire or power the W25Q32 breakout until its header pinout and supply input are identified.
- The W25Q32JV flash IC supply is 2.7–3.6 V. A breakout's input tolerance depends on its actual circuit; do not infer 5-V tolerance from the module form factor.
- Do not apply 5-V logic to ESP32 GPIOs or directly to W25Q32 signal pins.
- Do not connect the ATmega target to the ESP32 until voltage compatibility and the reset interlock have been reviewed.
- Do not rely on ESP32 software initialization alone to establish the target reset safe state.
- Keep the ECDSA signing private key out of the ESP32 and out of Git.
- CRC-32 is not an authentication mechanism.
- Do not claim secure anti-rollback if the version state can be rewritten by the attacker in the stated threat model.
- Do not mark a test passed without its observed result and supporting log/measurement.

## 7. Completion criteria for the full prototype

BFIM can be called a completed functional prototype only after all applicable items below are evidenced:

- [ ] Both missing components are acquired and exact markings recorded.
- [ ] Final schematic and BOM reviewed; KiCad ERC issues resolved.
- [ ] Power rails measured under idle and peak load.
- [ ] Reset interlock safe state measured across power/reset/failure cases.
- [ ] ATmega signature and fuse state read and documented.
- [ ] W25Q32 JEDEC ID, erase, write, read and read-back tests pass.
- [ ] Package format, signature coverage and serial framing frozen with test vectors.
- [ ] Host utility builds deterministic packages and signs them without exposing private key material.
- [ ] ESP32 firmware builds reproducibly.
- [ ] Valid and invalid cryptographic test vectors pass on the ESP32 implementation.
- [ ] ISP programming and target read-back comparison pass on hardware.
- [ ] Failure-injection tests demonstrate target remains reset.
- [ ] Anti-rollback claim matches the implemented protected storage and threat model.
- [ ] Test logs, known limitations, assembly/recovery instructions and release notes are complete.

## 8. Final assessment

**What is complete:** project definition, preliminary engineering/documentation baseline, package v1 and BFTR protocol specification, initial threat model/key-handling/state-machine documents, host reference utility, host unit-test suite, CI workflow and fail-closed ESP32 firmware scaffold.

**What is not complete:** final electrical design, complete ESP32 receiver/flash/crypto/ISP firmware, host-to-device interoperability, protected anti-rollback, hardware validation, PCB and release.

**Current overall result:** **BFIM is at the design-baseline plus initial host-software implementation stage, not a finished or validated prototype.** The next practical work is to close Gate 0 decisions and review the hardware design while the two missing components are procured. Hardware-specific bring-up must wait for those parts.
