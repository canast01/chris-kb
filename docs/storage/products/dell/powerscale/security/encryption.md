---
tags:
  - dell
  - security
description: "Dell PowerScale OneFS encryption: SED data-at-rest encryption, KMIP key management, SyncIQ TLS certificates, SMB 3 encryption and HTTPS certificates, from Dell's OneFS 9.13 guides."
---
# PowerScale — Encryption

<div class="kb-summary">
Encryption on PowerScale (OneFS 9.13): self-encrypting drives with local or external (KMIP) keys, SyncIQ traffic encryption with certificates, SMB 3 encryption, and HTTPS certificates, from Dell's OneFS guides.

*Applies to: PowerScale (Isilon) 9.x*
</div>

![PowerScale — Encryption](../../../../../assets/storage-dell-powerscale-security-encryption.svg)

## Before you begin

<!-- b1-ps -->
Facts and commands come from Dell's **PowerScale OneFS 9.13 CLI Administration Guide** and **Command Reference**.
Nothing was run on a real cluster. Encryption changes can stop replication or client access: use an approved change.

## Data at Rest: Self-Encrypting Drives

Dell's guide says data on self-encrypting drives (SEDs) is protected by encryption keys, held on the drive or on an
external key management server:

- A smartfailed SED has its keys deleted, so **removing it after a smartfail erases it cryptographically**. Smartfail
  is the preferred way to remove an SED.
- An SED locks when it loses power, and unlocks with its key when power returns.
- With external key management, **drives stay locked while the cluster can't reach the key server**.

External key servers are managed with `isi keymanager kmip servers list` and related commands. Check supported key
servers in Dell's PowerScale Supportability and Compatibility Guide.

## SyncIQ Traffic Encryption

SyncIQ encrypts traffic with mutual TLS. Each cluster needs its own identity certificate and the peer's CA, and the
peer's certificate in an allow list. Dell's steps, on each cluster:

```text
isi sync certificates server import <cluster-cert.pem> <cluster-key.pem> --name <name>
isi sync certificates server list -v
isi sync settings modify --cluster-certificate-id <full-id>
isi certificate authority import <peer-ca.pem> --name <name>
isi sync certificates peer import <peer-cert.pem> --name <name>
```

Then create the policy with `--target-certificate-id <peer-full-id>`. To make encryption mandatory for all
policies: `isi sync settings modify --encryption-required true`. Never share private keys with the peer.

## SMB 3 Encryption

| Scope | Setting |
|---|---|
| One share | `isi smb shares modify <share> --smb3-encryption-enabled yes` |
| One access zone | `isi smb settings zone modify --support-smb3-encryption yes` |
| Reject unencrypted access | `--reject-unencrypted-access yes` on the global or zone settings |

Rejecting unencrypted access blocks clients that can't use SMB 3 encryption. Check your clients first.

## HTTPS Certificates

The web interface uses HTTPS on port 8080 by default. Manage its certificate with:

```text
isi certificate server list
isi certificate server import <cert.pem> <key.pem> --name <name>
```

## Verify

- `isi sync settings view` shows the expected certificate and encryption setting
- SMB clients connect with encryption where it's required

---

## See also

- [Powerscale — Hardening](../hardening/)
- [Powerscale — Authentication](../authentication/)
- [Powerscale — Access Control](../access-control/)
