---
tags:
  - operations
  - security
description: "Back up the CyberArk Vault with PAReplicate, restore a Safe or the whole Vault, look after the keys, and switch to the DR Vault and back."
---
# CyberArk — Backup & Restore

<div class="kb-summary">
Back up the Vault, restore it, and switch to the DR Vault.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: down
q: "What happened?" {shape: diamond}
a: "Restore one Safe\nunder a new name"
b: "Switch to the DR Vault"
c: "Restore the whole Vault\nwith vendor support"
q -> a: "Data was deleted"
q -> b: "The Vault is down"
q -> c: "Both Vaults are lost"
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

## Before you begin

- **Access:** for backups, the built-in `Backup` user. For a full restore, the Master keys and two people
- **Changes:** a full restore or a switch affects everyone. Call vendor support first, unless you have practised it
- **Names:** replace anything in `<angle_brackets>` with your own value

!!! danger "Two Vaults must never be active at the same time"
    People and the CPM would then change passwords in both. You can't put that back together. Before you start one Vault, **be sure that the other one is stopped and can't start by itself**.

## What You Need to Get Everything Back

| What | Why |
|---|---|
| A backup of the Vault | The passwords and recordings |
| The **Operator** keys | Without them, no Vault can start |
| The **Master** keys and the Master password | Without them, a full restore isn't possible |
| Settings of PVWA, CPM and PSM, and the installers of **your version** | To build the other servers again |
| A way to work without CyberArk | Some passwords must also be in a physical safe |

**The DR Vault isn't a backup.** If someone deletes a Safe, it's also gone there.

## Back Up the Vault

The vendor recommends its own tool, *PrivateArk Replicator* (`PAReplicate`). It copies the encrypted data to **another** server. From there, your normal backup software can take it. Nothing has to be installed on the Vault.

1. Install the *Vault Backup Utility* on a Windows server that isn't the Vault.
2. Give the built-in user `Backup` a new password, and make a credential file for it with `CreateCredFile`. Then no password is in the script.
3. Run a full backup, for example once a week:

    ```bat
    PAReplicate.exe Vault.ini /LogonFromFile <backup_user.cred> /FullBackup
    ```

4. Without `/FullBackup`, it copies only the changes. Run this every day.
5. Look at `PAReplicate.log` after each run. Raise an alert if it fails, **or if it didn't run**.

Don't use exports with `PACLI` as a backup. If you have such files, they can hold passwords. Tell your security team.

## Restore One Safe

This works while the Vault is running. It doesn't overwrite anything: the Safe comes back **under a new name**.

1. Use a user with the right *Restore All Safes*. It must not be an owner of this Safe.
2. On the server with the backup:

    ```bat
    PARestore.exe Vault.ini <user> /RestoreSafe <safe> /TargetSafe <safe>-Restored
    ```

3. **The members don't come back.** Add them by hand.
4. Check the passwords. The CPM may have changed them since the backup. Then use *Verify*, and *Reconcile* if it fails.

Practise this every three months.

## Switch to the DR Vault

Check in **System Health** how far the DR Vault is behind. That's what you could lose.

There are two kinds:

- **Automatic:** the DR Vault checks the main one all the time. If it gets no answer, it takes over by itself, normally after 7 minutes. A network problem between the two is enough to start this
- **By hand:** you decide

By hand, for a single Vault. For a cluster, there are more steps:

1. If the main Vault still runs: stop the CPM, so that no more passwords change. Wait until **System Health** shows the DR Vault as up to date.
2. **Stop the main Vault.** Set its service so that it can't start by itself.
3. On the DR Vault, open `PADR.ini`, and set:

    ```ini
    EnableFailover=No
    ActivateManualFailover=Yes
    EnableDBSync=Yes
    ```

4. Restart the service *Disaster Recovery*. It syncs its database, starts the Vault, and then stops itself.
5. Look for errors in `PADR.log`. If the sync fails, call support, and don't try other settings.
6. PVWA, CPM and PSM find the DR Vault by themselves, **if its address is in their `Vault.ini`**. Check this today, and not during an outage.
7. Start the CPM. Sign in, and test Verify, Change and Connect.

## Go Back to the Main Vault

Changes were made on the DR Vault, so copy these back first. Don't just start the old one.

1. On the **main** Vault, set this in `PADR.ini`, and start the service *Disaster Recovery*:

    ```ini
    FailoverMode=No
    NextBinaryLogNumberToStartAt=-1
    ```

    The main Vault now gets a full copy from the DR Vault.

2. Wait until `PADR.log` says that it's finished without errors.
3. Stop the DR Vault.
4. Switch to the main Vault with the same steps as above.
5. On the DR Vault, set the two lines from step 1, and start its service *Disaster Recovery* again.
6. Check in **System Health** that it's up to date.

The vendor's page has the [status of every service after each step](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/initiating-dr-failback-to-production-vault.htm). Keep it next to you.

## Restore the Whole Vault

Only if the main **and** the DR Vault are lost. **Call support before you start,** and don't delete anything on the old servers.

In short:

1. Build a new Vault server with the **same version** and the **same Operator and Master keys**.
2. In `DBParm.ini`, set `BackupFilesDeletion=No`.
3. Copy the backup to the *Restored Safes* folder, and stop the Vault.
4. As an administrator, from the *Server* folder:

    ```bat
    CAVaultManager RecoverBackupFiles
    CAVaultManager RestoreDB
    ```

    The first one needs the Master keys. Take them out again as soon as it's done.

5. Set `BackupFilesDeletion` back to its old value, and start the Vault.

Use the [vendor's steps](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/restoring-safes-or-the-vault.htm) for your version, and not only this list.

## If a Key Was Handled Wrongly

An older version of this page told people to copy the private recovery key (`recprv.key`) from the Vault server. If it's on any server, share or backup, or if you followed those steps:

1. Tell your security team.
2. Before you delete anything, make sure that a good copy is in the physical safe.
3. Ask vendor support if the keys must be changed.

## Practise

| How often | What |
|---|---|
| Every day | Did the backup run? Is the DR Vault up to date? |
| Every three months | Restore one Safe |
| Once a year | Switch to the DR Vault **and back**. Restore the whole Vault on a separate network |

## Verify

- You can sign in, and the number of Safes and accounts is right
- Verify, Change and Connect work
- Exactly **one** Vault is active, and the other gets its changes
- The next backup worked

## See also

- [Health checks](../health-checks/index.md)
- [Encryption and keys](../../security/encryption/index.md)
- [Vendor: backup](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/backup-considerations.htm)
