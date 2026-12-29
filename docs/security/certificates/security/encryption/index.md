---
tags:
  - security
description: "How to protect private keys with an HSM or software, which key types and TLS versions to use, and what to do if a key is stolen."
---
# Certificates — Encryption

<div class="kb-summary">
How to keep private keys safe, and which keys and TLS versions to use.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: right
h: "HSM\nkey can't leave"
s: "Software key\ncan't be exported"
f: "Key in a file\neasy to copy"
h -> s: "less safe"
s -> f: "less safe"
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** administrator of the server or the CA
- **Changes:** test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## Where Is the Key?

| Certificate | Where to keep the key |
|---|---|
| Root CA | An HSM, offline. Without an HSM: an encrypted disk in a safe |
| Issuing CA | An HSM, if you can |
| Public code signing | **Hardware is required**: [the rule](https://cabforum.org/working-groups/code-signing/requirements) |
| Windows server | The Windows store, *not exportable* |
| Linux server | A file that only `root` can read |

**HSM and FIPS:** certificates for FIPS **140-2** are [historical](https://csrc.nist.gov/projects/cryptographic-module-validation-program) since 2026-09-21. For new hardware, ask for **FIPS 140-3**.

A TPM protects the key of **one computer**. It isn't a replacement for an HSM in a CA.

## Protect a Key File on Linux

```bash
sudo chown root:root /etc/ssl/private/app.key
sudo chmod 600 /etc/ssl/private/app.key
sudo ls -l /etc/ssl/private/app.key
```

- nginx and Apache read the key as `root` when they start. So the web user doesn't need any rights.
- Never put a key in Git, email, chat, a ticket or a container image.
- Make it with `umask 077`. Then nobody else can read it, not even for a moment.

## Which Key Does the CA Use?

These only read:

```powershell
certutil -getreg CA\CSP
certutil -cainfo
```

A CA that still signs with **SHA-1** needs a new certificate, and new certificates for everyone.

## Key Types

| Key | Use it? |
|---|---|
| ECDSA P-256 or P-384 | Yes |
| RSA 2048 or more | Yes |
| RSA 1024 | **No** |
| Signature with SHA-1 or MD5 | **No** |

More: [Standards](../../architecture/design-standards/index.md#which-key).

## TLS Versions

Use **TLS 1.2 and 1.3**. Turn off SSL 3.0, TLS 1.0 and TLS 1.1. For nginx:

```nginx
ssl_protocols TLSv1.2 TLSv1.3;
```

Take the full settings from the [TLS configurator](https://configurator.tlsref.org/). Check a server:

```bash
openssl s_client -connect <host>:443 -servername <host> -tls1_2 -brief </dev/null
openssl s_client -connect <host>:443 -servername <host> -tls1_3 -brief </dev/null
```

`CONNECTION ESTABLISHED` means that this version works. New versions of `openssl` can't test TLS 1.0 and 1.1 without extra settings. Use a TLS scanner for those.

## If a Key Is Stolen

1. Tell the security team.
2. Make a **new key** on a clean server. Never use the old one again.
3. Replace the certificate everywhere, then [revoke the old one](../../operations/procedures/index.md#revoke-a-certificate) with reason 1.
4. Find out who used the key, and since when.
5. **Is it the key of a CA?** Then all its certificates are in doubt. Stop the CA, keep the evidence, and call the security team and Microsoft at once.

## Verify

- [ ] No key file can be read by normal users
- [ ] Windows certificates are *not exportable*, unless there's a reason
- [ ] TLS 1.0 and 1.1 are off
- [ ] You know who to call if a key is stolen

## See also

- [Hardening](../hardening/index.md)
- [Backup and restore](../../operations/backup-restore/index.md)
- [Standards](../../architecture/design-standards/index.md)
