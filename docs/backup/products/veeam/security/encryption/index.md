---
tags:
  - veeam
  - security
description: "Encrypt Veeam backups, configuration backup and network traffic. Passwords, KMS, password loss protection, and locked backups."
---
# Veeam — Encryption

<div class="kb-summary">
How do you encrypt backups, and how do you make sure that you can still open them?

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
j: "Job"
k: "Password\nor KMS key"
r: "Encrypted\nbackup"
s: "Password store,\noutside Veeam"
j -> r
k -> r: "locks"
k -> s: "copy"
s -> r: "opens after\na disaster"
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

!!! danger "A lost password means lost backups"
    Veeam can't open an encrypted backup without the password. Keep it in **two places outside Veeam**, and test it.

## Before you begin

- **Access:** Backup Administrator
- **Changes:** how new backups are written. Old backups stay as they are
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values

## What to Encrypt

| Data | Encrypt? |
|---|---|
| Backups in the cloud, on tape, or at another site | **Always** |
| Configuration backup | **Always.** Without it, the backup has no passwords in it. With a hardened repository, Veeam even demands it |
| Backups on your own site | Better yes. Whoever copies the files has all your data |
| Traffic between Veeam servers | Yes, also inside your network |

## Turn It On for a Job

1. Edit the job > **Storage** > **Advanced** > **Storage** tab
2. Select **Enable backup file encryption**, and add a password or choose a KMS server
3. Save, and store the password in your password store **now**
4. Run the job. Check in your notes that this and all later backups need the password

**A good password:** 12 characters or more, with letters, numbers and signs. The hint must not give it away.

When you change the password, new backups use the new one. **Keep the old one** until the last backup with it is gone.

## Password Loss Protection

If you have a paid license and **Veeam Backup Enterprise Manager**, it can open backups when the password is lost.

- Turn it on in Enterprise Manager **before** you need it. Enterprise Manager's key must be part of the encryption when the backup is written
- The backup server must be connected to Enterprise Manager
- Export the Enterprise Manager keys, and store them safely. See [Veeam's guide](https://helpcenter.veeam.com/docs/vbr/userguide/encryption_password_loss_protection.html)

## Keys from a KMS

A *key management server* holds the keys instead of passwords.

- **If the KMS isn't reachable, encrypted jobs fail.** You also can't open backups on a new server without it
- Don't put the KMS only on machines that are protected with its keys
- You can't use KMS keys for the configuration backup. Use a password there

## Network Traffic

Main menu > **Network Traffic Rules**. Veeam encrypts traffic to **public** addresses by itself. For traffic inside your network, edit the rule and select **Encrypt network traffic**.

## Encrypted Isn't Locked

| | Encryption | Immutability |
|---|---|---|
| Stops | Reading by others | Changing and deleting |
| Doesn't stop | An attacker who deletes or encrypts the files again | An attacker who reads them |

You need both. For locked backups:

- **Hardened repository:** see [Design Standards](../../architecture/design-standards/index.md#hardened-repository)
- **Object storage:** turn on Object Lock and versioning when you make the bucket. **Don't set a default retention**: Veeam sets the date itself
- **Nobody can shorten a lock in the bucket**, not even you. Start with a short time, and look at the cost

## Test Once a Year

1. Take a server without any Veeam settings
2. Get the password from the password store. **Don't ask a colleague**
3. Import one encrypted backup, enter the password, and restore one file
4. Write down the date

## See also

- [Hardening](../hardening/index.md)
- [Backup and Restore](../../operations/backup-restore/index.md)
