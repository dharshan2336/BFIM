# Signing-key notes for the previous BFIM prototype

**Status:** Historical reference for the ESP32-to-ATmega package v1 design. This is not the key-management plan for the STM32 Project 07 bootloader.

## Previous design

The earlier host utility used ECDSA with the NIST P-256 curve. The host created packages and signed them with a private key. The ESP32 prototype was intended to verify the signature using a public key.

The private key was not to be stored in the repository or copied into the ESP32 firmware. Development and production keys were to be kept separate.

## Old development commands

From `software/host/`:

```bash
python -m pip install -r requirements.txt
python bfim_host.py keygen --private keys/dev_private.pem --public keys/dev_public.pem
```

The old utility creates an unencrypted PKCS#8 PEM private key and a SubjectPublicKeyInfo PEM public key. It attempts to restrict private-key file permissions on platforms that support POSIX permissions.

## Limits of the old design

The previous `--minimum-version` option checked a value supplied to the host utility. A version floor stored only in rewritable W25Q32 flash would not provide trusted anti-rollback protection.

The old prototype did not complete key rotation, revocation, production key provisioning or recovery from loss of the trust anchor.

## Current STM32 project

The STM32 image format and authenticity requirements have not yet been frozen. Before adding signature verification, the project must define the signature algorithm, signed fields, trust anchor, key storage and provisioning process. CRC and SHA-256 alone do not authenticate the firmware publisher.
