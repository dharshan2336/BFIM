# BFIM Architecture Decision Records

This file records the decisions that shape the current Project 07 implementation. A decision marked proposed or pending is not evidence of an implemented or tested feature.

## ADR-001 — Project 07 STM32/CMSIS architecture

**Status:** Accepted as current project direction  
**Date:** 26 December 2026

### Decision

BFIM will be developed as an STM32/CMSIS bootloader project. The bootloader validates an application image and selects it only when its metadata, bounds and integrity checks pass. The software will be structured into portable Embedded C modules and a target-specific CMSIS layer.

### Rationale

The supplied Project 07 specification identifies STM32/CMSIS engineering as the core focus and explicitly requires vector-table handling, flash layout, image header validation, CRC/hash, boot selection, host tests and interrupted-update simulation.

### Consequences

- The STM32 part number and board must be selected before committing device-specific addresses, erase geometry, linker scripts, startup code or CMSIS device headers.
- Host-side parsing and simulation can proceed without physical hardware.
- The prior ESP32-WROOM-32 + ATmega328P + W25Q32 design is retained as historical reference and is no longer the active Project 07 architecture.
- The ATmega328P-PU and W25Q32 breakout are unpurchased and are not blockers for current STM32 host software work.

## ADR-002 — Image validation and boot selection

**Status:** Accepted at requirements level; format details pending  
**Date:** 26 December 2026

### Decision

The image validator shall check, in order:
1. Minimum buffer length for the fixed header.
2. Magic, format version and header size.
3. Image length and overflow-safe bounds.
4. Target/slot constraints defined by the selected device.
5. CRC and cryptographic hash over explicitly defined byte ranges.
6. Vector-table and entry-point constraints before application hand-off.

The boot-selection state machine shall only select an image that has passed all required checks and has a valid committed state.

### Consequences

The exact header fields, byte order, CRC parameters, hash algorithm, signed region and commit representation must be specified in a versioned image-format document before parser implementation is frozen. CRC detects accidental corruption; a hash identifies image contents but does not authenticate the publisher.

## ADR-003 — Interrupted-update safety

**Status:** Accepted at model level; target implementation pending  
**Date:** 26 December 2026

### Decision

The update process shall not make an image bootable until its complete contents have been written and validated and the update commit condition has been satisfied. The simulator shall inject interruption at every update stage.

### Consequences

The state machine must define the previous-image recovery path, the no-valid-image recovery path and how partially written data is ignored. Whether the target uses A/B slots, a staging region or another arrangement depends on the selected STM32 flash geometry.

## ADR-004 — Portable core and CMSIS target separation

**Status:** Accepted  
**Date:** 26 December 2026

### Decision

Keep image parsing, CRC/hash interfaces, boot policy and update-state logic independent of STM32 register access. Isolate flash operations, UART output, reset/startup and vector-table hand-off behind target-specific interfaces.

### Consequences

Portable modules can be compiled and tested on the host. CMSIS device headers, startup files, linker script and hardware drivers are selected only after the exact STM32 device is confirmed.

## ADR-005 — Previous ESP32/ATmega design retained as historical work

**Status:** Superseded for Project 07  
**Date:** 26 December 2026

### Decision

The earlier ESP32 boot manager, ATmega328P target, W25Q32 external flash, BFIM package v1 and BFTR serial transport are not the active Project 07 architecture. Existing files are retained as historical/reference material until a separately approved cleanup is made.

### Consequences

Do not reuse the old ATmega target identifier, 32-KB image limit, ESP32 GPIO assignments or BFTR transport as if they were STM32 specifications. The legacy host utility is not yet a validator for the new STM32 image format.

## ADR-006 — Target selection remains open

**Status:** Open  
**Date:** 26 December 2026

The exact STM32 family, part number, board, flash geometry, CMSIS device pack and debug/programming interface have not been provided. No device-specific memory addresses or build settings will be guessed. Record the exact target before creating the production linker script or claiming a CMSIS target build.
