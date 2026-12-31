# Previous BFIM update state machine

**Status:** Historical behavioural specification for the ESP32-to-ATmega prototype. It is not the state machine for the STM32 Project 07 bootloader.

## Previous states

| State | Behaviour in the old design |
|---|---|
| SAFE_RESET | Hardware interlock held ATmega RESET asserted. |
| IDLE | Waited for a BEGIN frame while the target stayed in reset. |
| RECEIVING | Accepted bounded BFTR frames and staged the package. |
| STAGED | Confirmed that the declared package length had arrived. |
| VALIDATING | Re-read staged bytes and checked package structure, target, length, CRC, SHA-256 and ECDSA signature. |
| PROGRAMMING | Used ISP to erase and write the ATmega. |
| READBACK | Compared programmed target flash with the approved image. |
| COMPLETE | Reported success and allowed reset release after checks passed. |
| ERROR | Stopped programming, held reset asserted and reported a diagnostic. |

## Previous transition rules

The old design started in SAFE_RESET. It moved through reception, staging, validation, programming and read-back. A failure, timeout, storage fault, signature error, programming error or reset returned it to a safe state with the target held in reset.

A frame ACK meant only that the transport frame was received. Package acceptance, programming success and target release were separate results.

## Current STM32 work

The STM32 bootloader needs a state machine based on its own Flash layout and update method. At minimum, it must distinguish an image being written from one that has passed validation and has been committed. After reset or power loss, the bootloader must ignore incomplete images.

See [STM32/CMSIS architecture](stm32-cmsis-architecture.md) and [Project 07 verification plan](../tests/README.md) for the current requirements.
