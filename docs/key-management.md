# BFIM Signing Key Management

**Status:** Development guidance; production key ceremony not approved.

## 1. Key roles

- Host private key: ECDSA NIST P-256 signing key. It signs BFIM package v1 bytes and must never be copied to the ESP32 or committed to Git.
- ESP32 public key: the matching public key, used only to verify signatures.
- Development key: a disposable key for local tests and prototype packages.
- Production key: not yet provisioned. It needs a separately approved process for storage, backup, access control and recovery.

## 2. Development key generation

Run these commands from `software/host/`:

```bash
python -m pip install -r requirements.txt
python bfim_host.py keygen --private keys/dev_private.pem --public keys/dev_public.pem
```

The utility creates an unencrypted PKCS#8 PEM private key and a SubjectPublicKeyInfo PEM public key. On platforms that support POSIX permissions, it tries to restrict access to the private-key file to the owner. This is a development convenience, not a complete key vault.

## 3. Required handling

- Keep the private key outside the Git repository or on encrypted removable storage.
- Do not paste the private key into chat, issue trackers, Notion, logs or screenshots.
- Back up the key securely. If it is lost, packages signed with it can no longer be produced.
- Limit access to the signing workstation and key.
- Use a separate development key. Never use it as a production trust anchor.
- Provision only the public key to the ESP32 verifier.
- If the private key may have been compromised, stop updates. The current prototype does not have a completed key-rotation or revocation mechanism, so a new trust-anchor provisioning and recovery process must be defined.

## 4. Open decisions before production

- Encrypted private-key storage or hardware-backed signing.
- Key owner and dual-control approval.
- Backup and disaster recovery.
- Key rotation and revocation.
- ESP32 public-key provisioning and protection against unauthorized firmware replacement.
- Recovery if the trust anchor is lost or compromised.

**Important:** The host's `--minimum-version` option performs a local package check. It does not provide trusted anti-rollback protection. An attacker can modify a version floor stored in rewritable W25Q32 storage.
