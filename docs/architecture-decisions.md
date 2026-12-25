# BFIM Architecture Decision Records

This file tracks decisions, rationale, status and consequences. A proposed decision is not a validated implementation.

## ADR-001 — Initial target architecture

**Status:** Accepted as prototype baseline  
**Date:** 25 December 2026

**Decision**
- ESP32 DevKit V1 / ESP32-WROOM-32 is the boot manager.
- ATmega328P-PU DIP-28 is the initial target MCU.
- W25Q32JV 32-Mbit SPI NOR flash stages the package.
- SSD1306 I²C OLED, LEDs, push-button and 5 V active buzzer provide the user interface.
- A PC host application builds, signs and transfers packages over USB serial.

**Rationale**
This matches the existing BFIM design documentation and the initial proposed component set.

**Consequences**
The design remains a prototype baseline. Exact board revisions, component markings, voltage domains and clock/fuse configuration must be confirmed before schematic freeze.

## ADR-002 — Firmware authenticity and integrity primitives

**Status:** Proposed; pending test-vector implementation  
**Date:** 25 December 2026

**Decision**
- SHA-256 is used to digest the target firmware image.
- ECDSA over NIST P-256 authenticates a canonical package representation.
- CRC-32 is used only as an accidental-corruption check.
- The signing private key remains on the host; the ESP32 receives only the trusted public key.

**Rationale**
Separates accidental error detection, cryptographic digesting and signer authentication.

**Consequences**
The exact signature input, canonical serialization, signature encoding, public-key format and key provisioning procedure must be specified before implementation. Do not sign ambiguous JSON or ad-hoc concatenations.

## ADR-003 — BFIM package v1 and BFTR serial framing

**Status:** Accepted as prototype implementation baseline; ESP32 interoperability pending  
**Date:** 25 December 2026

**Decision**
Adopt the fixed-layout package and BFTR framing defined in [docs/package-format-and-transport.md](package-format-and-transport.md). Package v1 uses a 68-byte unsigned header, 64-byte raw ECDSA P-256 signature (r||s), and image bytes. Signature input is unsigned_header || image. Integer fields are little-endian; signature scalars are 32-byte big-endian. The default target ID is ATMEGA328P and the image limit is 32768 bytes.

BFTR uses a 4-byte magic, type, uint16 sequence, uint16 payload length, payload and CRC-32. DATA payloads carry a uint32 offset and up to 512 image/package bytes. Retries reuse the same sequence and frame bytes.

**Rationale**
A bounded binary parser and explicit signature coverage avoid ambiguous serialization and simplify cross-platform implementation.

**Consequences**
The Python host reference implementation is committed under software/host. The ESP32 receiver must implement this exact format. The signature is ECDSA-SHA256 over the 68-byte unsigned header concatenated with the complete image. Version enforcement remains non-secure until protected monotonic state is designed. Host/ESP32 interoperability test vectors are still required.

## ADR-004 — Anti-rollback storage

**Status:** Blocking open decision  
**Date:** 25 December 2026

**Problem**
A version counter stored only in rewritable W25Q32 flash can be rolled back by an attacker who can rewrite that flash.

**Options to evaluate**
1. Use a protected monotonic counter in an approved secure element.
2. Evaluate whether an ESP32 eFuse-backed monotonic version scheme is suitable for tracking the external ATmega target, including irreversible burn limits, recovery and exact silicon revision.
3. For a constrained demonstration, implement a clearly labelled non-secure version policy and do not claim adversarial anti-rollback protection.

**Decision rule**
Do not claim secure anti-rollback until the chosen storage mechanism, physical threat model, provisioning, recovery and irreversible operations have been reviewed and tested. Any added secure element requires approval of the revised BOM.

## ADR-005 — ESP32 GPIO12 must not drive the buzzer

**Status:** Accepted correction to previous draft  
**Date:** 25 December 2026

**Decision**
Remove GPIO12 from the buzzer-driver assignment. Select a non-strapping, available GPIO after checking the exact ESP32-WROOM-32 DevKit schematic and the full pin allocation.

**Rationale**
On the classic ESP32, MTDI/GPIO12 is a strapping pin used to select the internal flash supply voltage. Espressif documents that GPIO12 must be low at reset for modules using 3.3 V flash. A peripheral attached to GPIO12 can therefore interfere with boot if it changes the strap level.

**Consequences**
The old GPIO map in earlier drafts is not a frozen schematic. The pin map must be revised before hardware wiring and PCB design.

**References**
- https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/schematic-checklist.html
- https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/peripherals/sd_pullup_requirements.html

## ADR-006 — ATmega328P supply and clock policy

**Status:** Open pending exact part and fuse review  
**Date:** 25 December 2026

**Decision required**
Choose target supply voltage, clock source, fuse configuration, brown-out settings and ISP clock rate as one validated configuration.

**Rationale**
The ATmega328P supports a broad supply range, but maximum clock frequency depends on operating voltage. ISP serial clock must also be compatible with the target clock. A generic factory-fuse assumption is unsafe for previously programmed devices.

**References**
- https://www.microchip.com/en-us/product/ATmega328p
- https://ww1.microchip.com/downloads/en/devicedoc/atmel-7810-automotive-microcontrollers-atmega328p_datasheet.pdf

## ADR-007 — Target reset must fail safe in hardware

**Status:** Blocking open decision  
**Date:** 25 December 2026

**Decision required**
Design a hardware interlock whose default state holds target RESET asserted during ESP32 power-off, reset and boot, and which can only release the target after explicit successful verification and programming.

**Constraints**
- Do not rely only on a GPIO initialization call.
- Review power sequencing, unpowered pin leakage, pull-up/pull-down paths and target/ESP32 rail relationships.
- Verify the reset state with a meter/oscilloscope during power-up, reset, power loss and firmware crash.
- Do not publish the schematic as final until the interlock is independently reviewed.

## References consulted
- Espressif ESP32 hardware design guidelines and GPIO documentation.
- Espressif ESP32 OTA anti-rollback documentation.
- Microchip ATmega328P product page and datasheet.
- Winbond W25Q32JV datasheet.
