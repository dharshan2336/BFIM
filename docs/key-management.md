# BFIM Signing Key Management

**Status:** Development guidance; production key ceremony not approved.

## 1. Key roles

- Host private key: ECDSA NIST P-256 signing key. It signs BFIM package v1 bytes and must never be copied into the ESP32 or committed to Git.
- ESP32 public key: corresponding public key used only for signature verification.
- Development key: disposable key for local tests and prototype packages.
- Production key: not yet provisioned; requires a separately approved storage, backup, access-control and recovery process.

## 2. Development key generation

From `software/host/`:

```bash
python -m pip install -r requirements.txt
python bfim_host.py keygen --private keys/dev_private.pem --public keys/dev_public.pem
```

The utility writes an unencrypted PKCS#8 PEM private key and SubjectPublicKeyInfo PEM public key. It attempts to restrict private-key file permissions to owner read/write on platforms that support POSIX permissions. This is a convenience for development, not a complete key vault.

## 3. Required handling

- Keep the private key outside the Git repository or on encrypted removable storage.
- Do not paste the private key into chat, issue trackers, Notion, logs or screenshots.
- Back up the key securely; losing it means packages signed by it can no longer be produced.
- Restrict who can access the signing workstation and key.
- Use a separate development key. Never use the development key as a production trust anchor.
- Provision only the public key to the ESP32 verifier.
- If the private key is suspected compromised, the current prototype has no completed key-rotation/revocation mechanism. Stop updates and define a new trust-anchor provisioning/recovery process.

## 4. Open decisions before production

- Encrypted private-key storage / hardware-backed signing.
- Key owner and dual-control approval.
- Backup and disaster recovery.
- Key rotation and revocation.
- ESP32 public-key provisioning and protection against unauthorized firmware replacement.
- Recovery procedure if the trust anchor is lost or compromised.

**Important:** The host's `--minimum-version` option is a local package check. It does not create trusted anti-rollback protection. A version floor in rewritable W25Q32 storage is attacker-modifiable.
