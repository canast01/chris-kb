---
tags:
  - dell
  - security
description: "Check Unity XT encryption with uemcli: D@RE status and keystore backup, KMIP, TLS mode, FIPS 140 mode, iSCSI CHAP, NFS Kerberos and SMB encryption."
---
# Unity — Encryption

<div class="kb-summary">
How to check Unity XT encryption with Dell's Unisphere CLI guide: Data at Rest Encryption (D@RE) status and keystore backups, external key management (KMIP), the TLS mode and FIPS 140 mode, iSCSI CHAP, NFS Kerberos and SMB encryption.

*Applies to: Unity XT*
</div>

![Unity — Encryption](../../../../../assets/storage-dell-unity-security-encryption.svg)

## Before you begin

Commands, attributes and values come from Dell's **Unity Unisphere CLI User Guide** (version 5.5.5, Rev. A19,
September 2026). Recommendations are general security advice. Nothing here was run on a real array.

- **Access:** the **Operator** role (view only) is enough to check settings. Changes need an administrator or
  security administrator account and an approved change
- **Connection:** replace `<switches>` with your approved connection options, **including `-d <array>`**. See
  [CLI Reference](../operations/cli-reference.md#connect-safely)
- **Before a change:** record the current settings, check the impact on hosts, replication and management tools, and
  test outside production where you can

## Encryption Layers

| Layer | What protects it | How to check |
|---|---|---|
| Data at rest | **D@RE**: controller-based encryption of the whole system (physical arrays, licensed feature) | `/prot/encrypt show -detail` |
| Keys for D@RE | Internal key manager, or an external **KMIP** server | `/prot/encrypt show -detail` (`KMIP status`), `/prot/encrypt/kmip show` |
| Management traffic | TLS. **TLS mode** sets the lowest version allowed | `/sys/security show` |
| Crypto module | **FIPS 140 mode** | `/sys/security show` |
| iSCSI | **CHAP** checks who connects. **It doesn't encrypt the data**; protect iSCSI with a separate network | `/net/iscsi/config show`, `/remote/iscsi/chap show`, `/net/iscsi/reversechap show` |
| NFS | **Kerberos**: an NFS share's **Minimum security** of `krb5p` adds encryption | `/stor/prov/fs/nfs show -detail` |
| SMB | **SMB encryption** per share (`Encryption enabled`) | `/stor/prov/fs/cifs show -detail` |

## Data at Rest Encryption (D@RE)

Dell's guide describes D@RE as **controller-based encryption** that applies to the whole system; it isn't switched on
per pool. It's for physical arrays only, and needs its licence. Without the licence, some attributes are blank.

```text
uemcli <switches> /prot/encrypt show -detail
```

Example from Dell's guide:

```text
1:         Encryption mode        = Controller Based Encryption
           Encryption status      = Encrypted
           Percent encrypted      = 100.00%
           Backup keystore status = Backup keystore operation complete
           KMIP status            = Enabled
           SED status             = Locking enabled
```

| Attribute | Values (Dell's guide) | What to look for |
|---|---|---|
| Encryption mode | `Unencrypted`, `Controller Based Encryption` | Controller Based Encryption, if your policy needs D@RE |
| Encryption status | `Not encrypting`, `In progress`, `Encrypted`, `Scrubbing` | `Encrypted` |
| Percent encrypted | Percent of user data encrypted | 100% |
| Backup keystore status | `No operation required`, `Keystore is inaccessible`, `Backup keystore operation required`, `... in progress`, `... complete` | **Backup keystore operation required** means take a backup now |
| KMIP status | `Enabled`, `Disabled`, `Unsupported`, `Unknown` | Matches your key management design |
| SED status | `Locking Enabled`, `Locking Disabled`, `Unsupported` | Matches your design |

### Back up the keystore

Dell's guide says the keystore **must be backed up** with `uemcli -download` and **stored off the storage system**, and
recommends a new copy whenever the provisioned or hardware configuration changes.

```text
uemcli <switches> -download -d <folder> encryption -type backupKeys
```

After `-download`, `-d` is the **folder on your computer**. Keep the file in an approved, access-controlled place, never
on the array, and not with the array's passwords. The same `encryption` file type can also download the encryption
audit log (`-type auditLog -entries all` or `-entries YYYY-MM`).

## External Key Management (KMIP)

With D@RE and KMIP both enabled, the array uses an external KMIP-compliant key server. With KMIP disabled, it uses its
internal key manager.

```text
uemcli <switches> /prot/encrypt/kmip show      # Address, Port, Username, Timeout, State (Up, Down, Unknown)
uemcli <switches> /prot/encrypt/kmip verify    # tests the KMIP server settings
```

- KMIP server **addresses must be host names (FQDN)**: Dell's guide says IP addresses are no longer supported. A DNS
  server must be set up on the array
- The array tries the addresses from left to right
- Turning KMIP on (`/prot/encrypt set -kmipEnabled yes`) and setting the server (`/prot/encrypt/kmip set`) are
  changes. If you set the server password, use `-passwdSecure` so you're prompted for it, not `-passwd`

## Management Channel Encryption (TLS)

```text
uemcli <switches> /sys/security show
```

Example from Dell's guide:

```text
1:         FIPS 140 mode         = disabled
           TLS mode              = TLSv1.0 and above
           Restricted shell mode = enabled
```

**TLS mode** is the lowest TLS version the array accepts: `TLSv1.0 and above`, `TLSv1.1 and above`,
`TLSv1.2 and above` or `TLSv1.3 and above`. From **Unity OE 5.5**, the default is TLSv1.2, with TLS 1.0 and 1.1
disabled.

Raising the TLS mode (`/sys/security set -tlsMode TLSv1.2`) is a change. Dell's guide lists what can stop working:

- Replication to or from systems on OE versions **earlier than 4.3**
- Unisphere in a browser limited to older TLS versions: the login page won't load
- Unisphere CLI clients **5.0.2 and earlier**, which don't support TLS 1.2. Install client 5.0.3 or later first

### Check from outside the array

These OpenSSL commands (general tools, not from Dell's guide) show which versions the management address accepts:

```text
openssl s_client -connect <array>:443 -tls1_2 </dev/null 2>/dev/null | grep -E "Protocol|Cipher"   # should connect
openssl s_client -connect <array>:443 -tls1_1 </dev/null                                           # should fail
```

## FIPS 140 Mode

`FIPS 140 mode` in `/sys/security show` is `enabled` or `disabled` (default `disabled`). Turning it on
(`/sys/security set -fips140Enabled yes`) is a change: check the impact on your management tools and integrations with
Dell first.

## iSCSI CHAP Authentication

CHAP makes hosts prove who they are before they connect. **It doesn't encrypt iSCSI traffic.**

```text
uemcli <switches> /net/iscsi/config show        # CHAP required = yes or no
uemcli <switches> /remote/iscsi/chap show       # one-way CHAP accounts for hosts
uemcli <switches> /net/iscsi/reversechap show   # reverse (mutual) CHAP used by the array
```

- `CHAP required = yes` refuses hosts that don't use CHAP. Turning it on (`/net/iscsi/config set -chapRequired yes`) is
  a change: hosts without CHAP settings lose access
- Reverse CHAP lets each side check the other. Dell's guide says the reverse CHAP secret applies to all iSCSI nodes and
  must be different from every host CHAP secret
- When you set a secret, use the `-secretSecure` form so you're prompted for it

## NFS Kerberos Encryption

```text
uemcli <switches> /net/nas/kerberos show            # Kerberos settings for NAS servers
uemcli <switches> /stor/prov/fs/nfs show -detail    # each share's Minimum security
```

An NFS share's **Minimum security** is the least a client must use to mount it:

| Value | Meaning (Dell's guide) |
|---|---|
| `sys` | No Kerberos |
| `krb5` | Kerberos v5 authentication |
| `krb5i` | Kerberos v5 authentication and integrity |
| `krb5p` | Kerberos v5 authentication and integrity, **with encryption** |

Changing a share's `-minSecurity` is a change: clients that can't use that level can't mount the share.

## SMB Encryption

```text
uemcli <switches> /stor/prov/fs/cifs show -detail   # Encryption enabled = yes or no, per share
```

Turning it on for a share (`-enableCIFSEncryption yes` on `/stor/prov/fs/cifs set`) is a change: clients that don't
support SMB encryption lose access to that share.

## Encryption Compliance Summary

| Control | Command (after `uemcli <switches>`) | Expected |
|---|---|---|
| D@RE active | `/prot/encrypt show -detail` | Controller Based Encryption; Encrypted; 100% |
| Keystore backed up | `/prot/encrypt show -detail` | Not "Backup keystore operation required"; copy stored off the array |
| Key manager | `/prot/encrypt show -detail`, `/prot/encrypt/kmip show` | Matches your design; KMIP servers `Up` |
| TLS | `/sys/security show` | TLSv1.2 and above (or what your policy says) |
| FIPS 140 | `/sys/security show` | What your policy says |
| iSCSI CHAP | `/net/iscsi/config show` | `CHAP required = yes` where your policy needs it |
| NFS | `/stor/prov/fs/nfs show -detail` | `krb5p` on shares that need encryption |
| SMB | `/stor/prov/fs/cifs show -detail` | Encryption enabled on shares that need it |

## Verify

- Every check above was run against the right array (`/sys/general show` shows its name and serial number)
- The latest keystore backup is newer than the last configuration change and is stored off the array
- Results are recorded for the audit or change record

---

## See also

- [Unity — Hardening](../hardening/)
- [Unity — Authentication](../authentication/)
- [Unity — Access Control](../access-control/)
