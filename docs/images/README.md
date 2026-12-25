# BFIM Engineering Visual Assets

All diagrams in this directory are original, version-controlled SVG assets created for the BFIM repository. They are explanatory engineering visuals, not photographs or validated electrical schematics.

| Asset | Purpose | Status |
|---|---|---|
| [bfim-system-architecture.svg](bfim-system-architecture.svg) | Host, ESP32, W25Q32, ATmega and UI relationships | Conceptual architecture |
| [bfim-update-sequence.svg](bfim-update-sequence.svg) | Fail-closed firmware update lifecycle | Behavioural sequence |
| [bfim-hardware-interfaces.svg](bfim-hardware-interfaces.svg) | Proposed signal-level subsystem interfaces | Preliminary pin allocation |
| [bfim-power-domains.svg](bfim-power-domains.svg) | 5 V and 3.3 V power-domain separation | Preliminary power concept |

## Usage

Embed an asset in Markdown with a relative path, for example:

```markdown
![BFIM system architecture](images/bfim-system-architecture.svg)
```

The SVG source is directly editable as text. Keep the source in Git so future hardware or protocol changes can be reviewed in diffs.

## Safety and accuracy notes

- No diagram in this folder authorizes physical wiring.
- The hardware interface image uses proposed GPIO assignments; check the current [hardware design baseline](../../hardware/hardware-design-baseline.md).
- The power image is not a regulator schematic, load calculation or approved power tree.
- The reset interlock is a requirement and candidate concept only; it has not been electrically validated.
- Replace or supplement these conceptual visuals with reviewed KiCad schematic exports, PCB renders and real assembled-hardware photographs when those artifacts exist.
- Do not use generated component images as evidence of purchased parts, actual module pin order or successful assembly.
