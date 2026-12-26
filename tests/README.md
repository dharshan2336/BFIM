# Project 07 Verification Plan

**Status:** Test requirements defined; the new STM32 host parser and simulator tests have not yet been implemented or run.

## Acceptance criteria

- Every malformed test image is rejected.
- A valid image passes header, bounds, CRC and hash validation.
- An invalid application is never selected in the boot-flow test matrix.
- An interrupted update never makes a partial image bootable.
- When no valid image is available, the simulator enters the defined recovery/fail-safe state.

## Host image parser test matrix

| ID | Input | Expected result |
|---|---|---|
| IMG-001 | Valid image with correct metadata, CRC and hash | Accept |
| IMG-002 | Invalid magic | Reject |
| IMG-003 | Unsupported header version | Reject |
| IMG-004 | Header truncated at each field boundary | Reject |
| IMG-005 | Image truncated below declared length | Reject |
| IMG-006 | Declared length is zero when not permitted | Reject |
| IMG-007 | Declared length exceeds supplied buffer | Reject |
| IMG-008 | Declared length exceeds configured application slot | Reject |
| IMG-009 | Offset + length overflows integer range | Reject |
| IMG-010 | Bad CRC | Reject |
| IMG-011 | Bad cryptographic hash | Reject |
| IMG-012 | Invalid vector-table stack pointer | Reject |
| IMG-013 | Reset handler outside application range or misaligned | Reject |
| IMG-014 | Unknown or unsupported target identifier/configuration | Reject |

## Boot-flow and interrupted-update tests

| ID | Fault point / condition | Expected result |
|---|---|---|
| BOOT-001 | One valid committed image | Select that image |
| BOOT-002 | Invalid image only | Never select it; enter recovery |
| BOOT-003 | Two candidates, one invalid | Select only the valid committed candidate |
| BOOT-004 | No valid candidate | Enter recovery/fail-safe state |
| UPD-001 | Power loss before erase | Existing valid image remains eligible |
| UPD-002 | Power loss during erase | Incomplete destination is not selected |
| UPD-003 | Power loss during programming | Partial image is not selected |
| UPD-004 | Power loss during verification | Uncommitted image is not selected |
| UPD-005 | Power loss before commit marker | New image is not selected |
| UPD-006 | Power loss after commit | Selection follows the fully validated commit policy |
| UPD-007 | Corrupt commit metadata | Candidate rejected |
| UPD-008 | Restart with no valid image | Recovery/fail-safe state |

## Evidence rules

- Host test results are not hardware validation.
- A simulated power interruption is model evidence, not a physical power-cut test.
- CMSIS target compilation is not proof of correct flash programming or boot hand-off.
- UART logs must include the build identifier and the decision/result code.
- Every report must state the repository commit, tool versions, input fixture and observed output.
- Use PASS, FAIL, BLOCKED or NOT RUN. Never mark unexecuted tests as passed.

## Planned local workflow

1. Create and activate the project virtual environment.
2. Install pinned host test dependencies.
3. Run the host parser unit tests.
4. Run the boot-flow and interrupted-update model tests.
5. Compile portable Embedded C modules with strict warnings.
6. Run the CMSIS target build after the STM32 target is selected.
