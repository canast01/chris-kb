---
tags:
  - ceph
  - security
description: "Encrypt Ceph disks, single block images, S3 objects and network traffic, and keep the keys safe."
---
# Ceph — Encryption

<div class="kb-summary">
What can Ceph encrypt, and who holds the key?

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
direction: down

q: "What are you\nafraid of?" {shape: diamond}
a: "Encrypt the OSDs"
b: "Encrypt the RBD image\non the client"
c: "Encrypt the objects\nwith Vault keys"
d: "Encrypt the network\ntraffic (msgr2)"

q -> a: "stolen or\nold disks"
q -> b: "Ceph admins must\nnot read a VM disk"
q -> c: "S3 data needs\nits own keys"
q -> d: "someone listens\non the network"
```

| Method | Protects against | Who holds the key |
|---|---|---|
| Encrypted OSD | A stolen, sold or returned disk | The Ceph monitors |
| Encrypted RBD image | Also against Ceph admins | You, on the client |
| S3 with Vault | Access without Vault | Vault |
| S3 with your own key (SSE-C) | Also against Ceph admins | The app |
| Secure network mode | Listening on the network | Ceph makes it for each connection |

**An encrypted OSD doesn't protect you against a hacker who can log in to Ceph.** Ceph opens the disk for them.

## Before you begin

- If you lose the key, **you lose the data**. Decide first where the copy of the key is
- [Older versions of Ceph](https://docs.ceph.com/en/latest/security/CVE-2026-50152/) let any Ceph account read the disk keys. **[Update first](../../operations/install-upgrade/index.md#which-release)**
- Test on a test cluster, and plan the change

## Encrypt the OSDs

You choose this **when you make the OSD**. For an existing OSD, you must remove it and make it again, one at a time.

Write a file, for example `osd-encrypted.yaml`, with [`encrypted: true`](https://docs.ceph.com/en/latest/cephadm/services/osd/):

```yaml
service_type: osd
service_id: encrypted
placement:
  hosts:
    - ceph-node1
    - ceph-node2
    - ceph-node3
spec:
  data_devices:
    paths:
      - /dev/sdb
      - /dev/sdc
  encrypted: true
```

```bash
# Only a preview. Check every disk
ceph orch apply -i osd-encrypted.yaml --dry-run
```

If the list is right, run it again without `--dry-run`. For one disk:

```bash
ceph orch daemon add osd ceph-node1:data_devices=/dev/sdb,encrypted=true
```

**An older version of this page used the options `--data-encrypt` and `--encrypted`. They don't exist.** If you followed it, check whether your disks are really encrypted:

```bash
# On each server with OSDs. Every OSD should show "encrypted  1"
cephadm ceph-volume lvm list
```

### Keep the keys safe

The monitors hold the keys. If you lose **all** monitors and have no copy, the data on encrypted OSDs is gone.

```bash
# Shows only the names, not the keys
ceph config-key ls | grep dm-crypt
```

To save them, use [`ceph-config-export.sh`](../../operations/backup-restore/index.md) and encrypt the result. Don't show a key on the screen or put it in a ticket.

## Encrypt one RBD image

The client encrypts the data, so Ceph never sees it. These are [Ceph's own steps](https://docs.ceph.com/en/latest/rbd/rbd-encryption/).

!!! danger "Only for a new, empty image"
    `encryption format` writes over the start of the image and **doesn't check for data**.

```bash
rbd create --size 50G rbd/secret-vol
rbd encryption format rbd/secret-vol luks2 /root/secret-vol.pass
rbd resize --size 50G --encryption-passphrase-file /root/secret-vol.pass rbd/secret-vol

# Always with "-t nbd". Without it, you see the raw, encrypted data
rbd device map -t nbd -o encryption-passphrase-file=/root/secret-vol.pass rbd/secret-vol
```

- Protect the password file with `chmod 600`, and keep a copy in your password vault
- Did you map it without `-t nbd`? **Don't write to it.** That can destroy the image
- It doesn't work together with the journaling feature

## Encrypt S3 objects

All of these need HTTPS.

### With keys from Vault

There are [two ways](https://docs.ceph.com/en/latest/radosgw/encryption/), and **both need Vault** (or another key server for SSE-KMS):

| | SSE-S3 | SSE-KMS |
|---|---|---|
| Who makes the keys? | Ceph, in Vault | You, in Vault |
| The user asks for | `AES256` | `aws:kms` and the name of a key |
| Settings start with | `rgw_crypt_sse_s3_` | `rgw_crypt_` |

SSE-KMS, with the Vault agent on each RGW server:

```bash
ceph config set client.rgw rgw_crypt_s3_kms_backend vault
ceph config set client.rgw rgw_crypt_vault_auth agent
ceph config set client.rgw rgw_crypt_vault_addr http://127.0.0.1:8100
ceph config set client.rgw rgw_crypt_vault_secret_engine transit
```

SSE-S3:

```bash
ceph config set client.rgw rgw_crypt_sse_s3_backend vault
ceph config set client.rgw rgw_crypt_sse_s3_vault_auth agent
ceph config set client.rgw rgw_crypt_sse_s3_vault_addr http://127.0.0.1:8100
ceph config set client.rgw rgw_crypt_sse_s3_vault_secret_engine transit
```

Restart the gateways after that, one service at a time: `ceph orch restart <rgw service>`.

- **Use the [Vault agent](https://docs.ceph.com/en/latest/radosgw/vault/).** A normal Vault token ends after a while, and Ceph doesn't renew it. Never use a root token
- Use different places in Vault for SSE-S3 and SSE-KMS
- If Vault is down, nobody can read these objects. Make Vault as reliable as Ceph
- **Never delete a key in Vault** while an object still uses it

An older version of this page had a setting called `secrettable` that let Ceph keep the keys itself. It doesn't exist.

### With a key from the app (SSE-C)

```bash
aws s3 cp file.dat s3://mybucket/file.dat --endpoint-url https://s3.example.com \
  --sse-c AES256 --sse-c-key fileb:///secure/key.bin
```

The app sends the same 32-byte key every time. If the app loses it, nobody can read the file again.

## Encrypt the network traffic

Between Ceph servers and clients this is the "secure mode" of msgr2. **Older clients can lose access.** Follow the [safe steps](../authentication/index.md#change-encryption-and-connection-settings-safely), and test each kind of client. To look at the settings now:

```bash
ceph config get mon ms_cluster_mode
ceph config get osd ms_service_mode
```

For the dashboard and S3, use HTTPS. See [Hardening](../hardening/index.md).

## Does it make Ceph slower?

A little. It depends on your processors and disks, so measure it on your own test cluster. The old page gave exact percentages without a source, so we removed them.

## See also

- [Data Encryption](../../../../../security/data-protection/data-encryption/index.md) and [Key Management](../../../../../security/data-protection/key-management/index.md)
- [Hardening](../hardening/index.md)
