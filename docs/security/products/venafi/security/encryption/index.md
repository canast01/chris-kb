---
tags:
  - security
description: "How Venafi protects keys and passwords: the software key, the HSM, changing the HSM PIN, private keys, TLS versions and checking other servers."
---
# Venafi — Encryption

<div class="kb-summary">
How Venafi protects private keys and passwords, and what you must do yourself.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
p: "Private keys\nand passwords"
k: "Software key\nor HSM key"
d: "SQL database"
p -> k: "encrypted with"
k -> d: "stored in"
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- **Access:** the local master administrator, and administrator on the servers
- **Changes:** a wrong key or PIN can stop **all** Venafi servers. Test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## The Key for the Database

Private keys, passwords and other secrets are encrypted before they go into the database. You choose where the key for this is:

| | Software key | HSM |
|---|---|---|
| What it is | An AES-256 key in the Windows registry of each server | The key stays in a special device |
| Who could steal it | An administrator of any Venafi server | Much harder |
| Backup | **You must [export it](../../operations/backup-restore/index.md#export-the-software-key)** | With the steps of the HSM vendor |
| Same on all servers? | Yes, it must be | Yes, the same HSM keys |

You can use both. Without the key, the database backup is **useless**.

## Protect the Software Key

- Every administrator of a Venafi server can take the key. So treat these servers like a CA
- Backups and snapshots of the **server** contain the key too. Encrypt them
- Keep the exported file away from the database backup. **With both, someone can read everything**

## Change the HSM PIN

!!! danger "Wrong PINs can lock the HSM"
    Each wrong PIN counts. Check the PIN before you start, and before you try again.

1. Change the PIN **on the HSM** first.
2. On a Venafi server, open a command prompt as administrator in `C:\Program Files\Venafi\Platform`.
3. Run this. It asks for the PIN and the password, so they don't stay in the history:

    ```text
    TppConfiguration.exe -hsmpin -username:<local_master_administrator>
    ```

4. It must end with code **0**. With **403**, the HSM refused the PIN and nothing was changed. With **404**, only this server was changed: read the message, solve it, and run it again.
5. Restart the services and IIS.
6. Do the same on **every** server.

This is for 26.2. In older versions, use the guide for your version.

## Private Keys

- Best: **make the key on the server that uses it**, and only send the CSR. Then Venafi never has the key
- If Venafi makes the key, people with *Private Key Read* can download it. Give this to very few people
- Turn off *Reuse Private Key* on the folder. Then each renewal gets a new key
- *Master Admins* can read all private keys

## TLS Versions

This is for connections **from** Venafi to other servers. It's in the **Platforms** tree, on the *Platforms* object:

| Version | Setting |
|---|---|
| SSL 3.0, TLS 1.0, TLS 1.1 | Off |
| TLS 1.2 | On (the only one that's on by default) |
| TLS 1.3 | On |

After a change, reset IIS and restart the log service. For connections **to** Venafi, the TLS settings of Windows count.

## Check Other Servers

!!! warning "The default is no check"
    *Certificate Verification* is **None** by default. Venafi then talks to a server even if its certificate is wrong, and only writes a warning.

1. Look for the event *Certificate Verification Warning*, and solve each one.
2. Set the *Verification Mode* to **Strict**.
3. Leave *Check CRL* on *When Possible*, or use *Always* if your CRLs are always reachable.
4. Restart the log service, and check that logs still arrive.

## The Database Connection

Encrypt the connection to SQL Server too, and encrypt the database backups. Certificate names and settings aren't secret in the database, but they show an attacker where to look.

## See also

- [Hardening](../hardening/index.md)
- [Backup and restore](../../operations/backup-restore/index.md)
- [Vendor: encryption choices](https://docs.venafi.com/Docs/current/TopNav/Content/Install/r-vcc-encryption-files.php)
- [Vendor: HSM connection and PIN](https://docs.venafi.com/Docs/current/TopNav/Content/TPP-DisasterRecovery/r-tpp-DisasterRecovery-HSMRecovery.php)
- [Vendor: server settings](https://docs.venafi.com/Docs/current/TopNav/Content/Configuration/r-objects-tppServer-config.php)
