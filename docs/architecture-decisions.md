# BFIM Architecture Decision Records

This file records the project's decisions, the reasons for them, their status and their consequences. A proposed decision does not mean that the design has been implemented or tested.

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

This setup matches the existing BFIM design documents and the initial component list.

**Consequences**

This remains a prototype baseline. The exact board revisions, component markings, voltage domains and clock/fuse configuration must be checked before the schematic is frozen.

## ADR-002 — Firmware authenticity and integrity primitives

**Status:** Proposed; pending test-vector implementation  
**Date:** 25 December 2026

**Decision**
- SHA-256 is used to digest the target firmware image.
- ECDSA over NIST P-256 authenticates a canonical package representation.
- CRC-32 is used only to detect accidental corruption.
- The signing private key stays on the host. The ESP32 receives only the trusted public key.

**Rationale**

These choices separate accidental-error detection, cryptographic digesting and signer authentication.

**Consequences**

Before implementation, the project must specify the exact signature input, canonical serialization, signature encoding, public-key format and key-provisioning procedure. Do not sign ambiguous JSON or ad-hoc concatenations.

## ADR-003 — BFIM package v1 and BFTR serial framing

**Status:** Accepted as prototype implementation baseline; ESP32 interoperability pending  
**Date:** 25 December 2026

**Decision**

Use the fixed-layout package and BFTR framing defined in [docs/package-format-and-transport.md](package-format-and-transport.md). Package v1 has a 68-byte unsigned header, a 64-byte raw ECDSA P-256 signature (r||s), and the image bytes. The signature input is unsigned_header || image. Integer fields are little-endian; signature scalars are 32-byte big-endian. The default target ID is ATMEGA328P and the image limit is 32768 bytes.

BFTR uses a 4-byte magic, type, uint16 sequence, uint16 payload length, payload and CRC-32. DATA payloads contain a uint32 offset followed by up to 512 image/package bytes. Retries use the same sequence and frame bytes.

**Rationale**

A bounded binary parser and clearly defined signature coverage avoid ambiguous serialization and make cross-platform implementation easier.

**Consequences**

The Python host reference implementation is committed under software/host. The ESP32 receiver must follow this exact format. The signature is ECDSA-SHA256 over the 68-byte unsigned header concatenated with the complete image. Version enforcement is not secure until protected monotonic state is designed. Host/ESP32 interoperability test vectors are still needed.

## ADR-004 — Anti-rollback storage

**Status:** Blocking open decision  
**Date:** 25 December 2026

**Problem**

A version counter stored only in rewritable W25Q32 flash can be rolled back by an attacker who can rewrite that flash.

**Options to evaluate**
1. Use a protected monotonic counter in an approved secure element.
2. Check whether an ESP32 eFuse-backed monotonic version scheme can track the external ATmega target, including irreversible burn limits, recovery and the exact silicon revision.
3. For a limited demonstration, implement a clearly labelled non-secure version policy and do not claim protection against adversarial rollback.

**Decision rule**

Do not claim secure anti-rollback until the storage mechanism, physical threat model, provisioning, recovery and irreversible operations have been reviewed and tested. Any secure element added to the design requires approval of the revised BOM.

## ADR-005 — ESP32 GPIO12 must not drive the buzzer

**Status:** Accepted correction to previous draft  
**Date:** 25 December 2026

**Decision**

Remove GPIO12 from the buzzer-driver assignment. Select an available GPIO that is not a strapping pin after checking the exact ESP32-WROOM-32 DevKit schematic and the full pin allocation.

**Rationale**

On the classic ESP32, MTDI/GPIO12 is a strapping pin that selects the internal flash supply voltage. Espressif documents that GPIO12 must be low at reset for modules using 3.3 V flash. A peripheral connected to GPIO12 could therefore interfere with boot if it changes the strap level.

**Consequences**

The GPIO map in earlier drafts is not a frozen schematic. Revise the pin map before wiring or PCB design.

**References**
- https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/schematic-checklist.html
- https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/peripherals/sd_pullup_requirements.html

## ADR-006 — ATmega328P supply and clock policy

**Status:** Open pending exact part and fuse review  
**Date:** 25 December 2026

**Decision required**

Choose the target supply voltage, clock source, fuse configuration, brown-out settings and ISP clock rate as one validated configuration.

**Rationale**

The ATmega328P supports a range of supply voltages, but its maximum clock frequency depends on the operating voltage. The ISP serial clock must also suit the target clock. It is unsafe to assume that a previously programmed device still has its factory fuse settings.

**References**
- https://www.microchip.com/en-us/product/ATmega328p
- https://ww1.microchip.com/downloads/en/devicedoc/atmel-7810-automotive-microcontrollers-atmega328p_datasheet.pdf

## ADR-007 — Target reset must fail safe in hardware

**Status:** Blocking open decision  
**Date:** 25 December 2026

**Decision required**

Design a hardware interlock that holds target RESET asserted by default while the ESP32 is powered off, resetting or booting. The target can be released only after successful verification and programming have been explicitly confirmed.

**Constraints**
- Do not rely only on a GPIO initialization call.
- Review power sequencing, unpowered pin leakage, pull-up/pull-down paths and the relationship between target and ESP32 power rails.
- Check the reset state with a meter or oscilloscope during power-up, reset, power loss and firmware crash.
- Do not mark the schematic final until the interlock has been independently reviewed.

## References consulted

- Espressif ESP32 hardware design guidelines and GPIO documentation.
- Espressif ESP32 OTA anti-rollback documentation.
- Microchip ATmega328P product page and datasheet.
- Winbond W25Q32JV datasheet.
