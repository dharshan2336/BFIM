# BFIM Prototype Release Checklist

**Purpose:** Use this checklist to decide whether the project is ready for a repeatable engineering demonstration. Passing it does not provide production security certification.

## Requirements and architecture

- [ ] Requirements are reviewed and testable.
- [ ] Threat model and physical-access assumptions are approved.
- [ ] Architecture decisions and open limitations are current.
- [ ] Package v1 and BFTR framing are frozen and interoperable.
- [ ] Test vectors cover valid and invalid package cases.

## Hardware

- [ ] Exact component variants and datasheets are recorded.
- [ ] KiCad schematic and PCB files are committed.
- [ ] ERC is clean or all exceptions are justified.
- [ ] BOM matches the schematic.
- [ ] Power rails are measured under idle and peak load.
- [ ] Reset interlock defaults to asserted through ESP32 power-off, reset, boot and fault.
- [ ] W25Q32 module VCC and logic levels are verified.
- [ ] ATmega clock/fuses and ISP clock compatibility are recorded.
- [ ] Assembly photographs match the released revision.

## Firmware and host software

- [ ] ESP32 firmware builds reproducibly from a clean checkout.
- [ ] Dependencies and toolchain versions are pinned.
- [ ] Host package utility installs from documented instructions.
- [ ] Host unit tests pass in CI.
- [ ] ESP32 parser, flash driver, crypto verifier and ISP programmer are implemented.
- [ ] Host/ESP32 protocol interoperability tests pass.
- [ ] Device result semantics distinguish transport ACK, package acceptance and update success.

## Security

- [ ] Private signing key is not in Git history or repository artifacts.
- [ ] Public-key provisioning is documented.
- [ ] Signature covers all security-relevant package fields and image bytes.
- [ ] Protected anti-rollback mechanism is implemented and tested, or the feature is explicitly labelled demo-only.
- [ ] Direct ISP bypass and physical access limitations are disclosed.
- [ ] Failure and power-interruption tests prove fail-closed behaviour.

## Verification

- [ ] All required positive and negative tests have evidence.
- [ ] Target read-back matches the approved image.
- [ ] RESET is released only after successful verification and read-back.
- [ ] Test reports include hardware revision, logs and measurements.
- [ ] Known defects and limitations are published.

## Documentation and release hygiene

- [ ] README and technical documentation match actual implementation.
- [ ] Diagrams are updated to the released design and labelled with status.
- [ ] No conceptual diagram is presented as a tested schematic.
- [ ] Installation, operation, recovery and troubleshooting instructions are complete.
- [ ] Release notes, version and commit are recorded.
- [ ] License decision is made explicitly.

**Release rule:** If a security-critical item is incomplete, do not describe BFIM as a secure or production-ready bootloader. State the exact demonstrated scope and limitations.
