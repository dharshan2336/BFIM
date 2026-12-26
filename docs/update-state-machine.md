# BFIM Update State Machine

**Status:** Behavioural specification; ESP32 implementation pending.

## States

| State | Required behaviour |
|---|---|
| SAFE_RESET | Hardware interlock holds ATmega RESET asserted. Default on power-up/reset/fault. |
| IDLE | Await BEGIN; target remains reset. |
| RECEIVING | Accept bounded BFTR frames and stage package; target remains reset. |
| STAGED | Exact declared byte count received; target remains reset. |
| VALIDATING | Re-read staged bytes; validate package structure, target, length, CRC, SHA-256, ECDSA signature and supported version policy. |
| PROGRAMMING | ISP erase/write only after all package checks pass; target remains under reset control required for ISP. |
| READBACK | Read programmed target flash and compare with exact approved image. |
| COMPLETE | Report success; release target reset only after all required success checks and explicit authorization. |
| ERROR | Latch error, disable programming, keep target reset asserted, report diagnostic. |

## Transition rules

- Boot -> SAFE_RESET. The hardware safe state must not depend on application code.
- SAFE_RESET -> IDLE only after hardware/peripheral initialization succeeds. The target stays in reset.
- IDLE -> RECEIVING only after a valid BEGIN request.
- RECEIVING -> STAGED only after all declared bytes arrive in order and the transaction is complete.
- STAGED -> VALIDATING only after the complete package has been read back from staging storage.
- VALIDATING -> PROGRAMMING only if all structural and cryptographic checks pass and the version policy is supported.
- PROGRAMMING -> READBACK only if all ISP writes report success.
- READBACK -> COMPLETE only if every programmed byte matches the approved image.
- Any unexpected frame, timeout, storage fault, signature failure, ISP error, mismatch, watchdog reset or internal error -> ERROR or SAFE_RESET with the target held in reset.
- No error handler may release RESET.
- After power loss, restart at SAFE_RESET. Do not assume that a previously staged package has already been authenticated.

## User-visible result semantics

- Frame ACK: a transport frame was accepted.
- Package accepted: package structure and signature passed.
- Update success: target was programmed and read-back matched.
- Target released: only after update success and hardware interlock authorization.

Keep these statuses separate. An ACK does not mean that the package has been authenticated or the update has succeeded.
