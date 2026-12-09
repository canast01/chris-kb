---
tags:
  - dell
  - security
description: "Unity XT access control with read-only uemcli checks: the five management roles, local and LDAP accounts, password settings, iSCSI CHAP, NFS host access and SMB shares."
---
# Unity — Access Control

<div class="kb-summary">
Who can do what on Unity XT, with read-only checks from Dell's Unisphere CLI guide: management roles, local and LDAP accounts, password and session settings, iSCSI CHAP, NFS share host access and SMB share options.

*Applies to: Unity XT*
</div>

![Unity — Access Control](../../../../../assets/storage-dell-unity-security-access-control.svg)

## Before you begin

Commands, roles and options come from Dell's **Unity Unisphere CLI User Guide** (version 5.5.5, Rev. A19, September
2026). Recommendations are general security advice. Nothing here was run on a real array.

- **Access:** the **Operator** role (view only) is enough for the checks. Changes need the right role and an approved
  change
- **Connection:** replace `<switches>` with your approved connection options, **including `-d <array>`**. See
  [CLI Reference](../operations/cli-reference.md#connect-safely)
- **Before a change:** record the current settings. Removing access can stop hosts, users or backups

## Management Roles

Every Unisphere, Unisphere CLI and REST API account has one role. Dell's guide lists five:

| Role (`-role` value) | What it's for (Dell's guide) | Typical use (general advice) |
|---|---|---|
| Administrator (`administrator`) | Full administration | A few named administrators and a break-glass account |
| Storage Administrator (`storageadmin`) | Storage administration | Storage engineers |
| Operator (`operator`) | **View only** | Monitoring, on-call staff, auditors, read-only scripts |
| Security Administrator (`securityadministrator`) | Security settings | Security team |
| VMware Administrator (`vmadmin`) | Only to register the system as a VASA provider in vCenter | The vCenter VASA connection |

```text
uemcli <switches> /user/account show    # every account with its Type and Role
```

## Local and LDAP Accounts

An account's type is `local`, `ldapuser` (one directory user) or `ldapgroup` (everyone in a directory group). Mapping
directory groups to roles means access follows group membership, and leavers lose access when they leave the group.

```text
uemcli <switches> /user/account show
uemcli <switches> /net/ldap show       # directory used for management sign-in
```

- Keep local administrator accounts to a minimum: ideally one break-glass account, stored in your password vault and
  changed after each use
- Give each person their own account, or an LDAP group mapping, so the logs show who did what
- LDAP names are case-sensitive and are given without the domain name
- Adding, changing or removing accounts (`/user/account create`, `set`, `delete`) is a change. Use `-passwdSecure`
  for passwords. **Check you aren't removing the last working administrator access**

See [Authentication](authentication.md) for how sign-in works.

## Password and Session Settings

On systems with STIG enabled, `/user/account/settings` sets password length, reuse, expiry, lockout and the idle session
timeout. See [Hardening](hardening.md#password-and-lockout-settings) for the options and Dell's default values.

```text
uemcli <switches> /user/account/settings show
```

## iSCSI CHAP

| CHAP mode | What it does | Advice |
|---|---|---|
| None (`CHAP required = no`, no accounts) | Any initiator that can reach the target can try to connect | Use only on an isolated iSCSI network |
| One-way | The array checks the host's CHAP secret | The minimum where your policy requires CHAP |
| Reverse (mutual) | The host also checks the array | Better where hosts support it |

```text
uemcli <switches> /net/iscsi/config show        # CHAP required
uemcli <switches> /remote/iscsi/chap show       # CHAP accounts for hosts
uemcli <switches> /net/iscsi/reversechap show   # reverse CHAP
```

Dell's guide says the reverse CHAP secret applies to all iSCSI nodes and must be different from every host CHAP
secret. Setting `CHAP required = yes` is a change: hosts without CHAP settings lose access. CHAP doesn't encrypt
traffic.

## NFS Share Access

Each NFS share has a **default access** for hosts that aren't listed, plus host lists that override it.

```text
uemcli <switches> /stor/prov/fs/nfs show -detail   # Default access and the host lists per share
```

| Access | Meaning (Dell's guide) | Host list option |
|---|---|---|
| `na` (**default**) | No access to the share or its snapshots | `-naHosts` |
| `ro` | Read-only | `-roHosts` |
| `rw` | Read/write | `-rwHosts` |
| `roroot` | Read-only, and the client's root user has root access | `-roRootHosts` |
| `root` | Read/write with root access, including setting access controls for other accounts | `-rootHosts` |

- Keep `Default access` at `na` and list the hosts that need access
- Give `root` or `roroot` only to hosts that need it, such as a backup server, and record why
- Set **Minimum security** to Kerberos where your policy needs it; see [Encryption](encryption.md#nfs-kerberos-encryption)
- Changing a share's access (`/stor/prov/fs/nfs -id <id> set ...`) is a change: hosts removed from a list lose access

## SMB Share Access

```text
uemcli <switches> /stor/prov/fs/cifs show -detail   # SMB shares and their options
uemcli <switches> /net/nas/cifs show                # SMB servers and their domain
```

Who can open files is controlled by the share and file permissions in Windows, using domain groups. General advice:
don't leave a share open to everyone; grant access to the domain groups that need it and use file permissions for
detail. **Access-based enumeration** (`-enableABE yes`) hides folders that a user can't open, and **SMB encryption**
(`-enableCIFSEncryption yes`) encrypts traffic for that share. Changing either is a change.

## Management Network Access

Limit management access (Unisphere, Unisphere CLI, REST API and SSH) to the management network, jump hosts and
monitoring servers with your network firewall. This is general advice. Keep service SSH off unless it's needed; see
[Hardening](hardening.md#service-access).

## Reviewing Access

| Check | How |
|---|---|
| Accounts and roles | `uemcli <switches> /user/account show`: compare with the approved list |
| Sign-in and audit messages | Your log server, fed by `/sys/rlog` (categories `audit` and `authentication`) |
| NFS host lists | `uemcli <switches> /stor/prov/fs/nfs show -detail` |
| iSCSI CHAP | `uemcli <switches> /net/iscsi/config show` |

Review at least as often as your policy says, and after people leave.

## Verify

- Every account in `/user/account show` belongs to a named person, group or approved service
- No share gives access to hosts that don't need it
- Results and any differences from policy are recorded, with an owner

---

## See also

- [Unity — Authentication](../authentication/)
- [Unity — Hardening](../hardening/)
- [Unity — Encryption](../encryption/)
