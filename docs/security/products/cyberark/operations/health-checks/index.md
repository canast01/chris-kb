---
tags:
  - operations
  - security
description: "Daily, weekly and monthly checks for CyberArk: System Health, services, failed password changes, DR replication, backup, recordings and access."
---
# CyberArk — Health Checks

<div class="kb-summary">
Check every day that CyberArk works, and that the DR Vault and backup are current.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: right
a: "Parts\nconnected?"
b: "DR Vault\nup to date?"
c: "Backup\nworked?"
d: "Failed\npasswords?"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

## Before you begin

- **Access:** the right *View system health*, or a member of *Vault Admins*. For the services, an administrator of the server
- **Changes:** these checks change nothing
- **Names:** replace anything in `<angle_brackets>` with your own value

## Run This Routine

**1. Look at System Health.** In the website, open **System Health**. Or with [psPAS](../cli-reference/index.md):

```powershell
New-PASSession -BaseURI "https://<pvwa>" -Credential (Get-Credential) -type LDAP
"PVWA", "CPM", "SessionManagement" | ForEach-Object { Get-PASComponentDetail -ComponentID $_ }
"FailedChange", "FailedVerify", "FailedReconcile" | ForEach-Object {
    "$_`: $(@(Get-PASAccount -savedFilter $_).Count)"
}
Close-PASSession
```

| Check | Good | If not |
|---|---|---|
| Each part | Connected | [A part can't sign in](../../troubleshooting/common-issues/index.md#a-part-cannot-sign-in-to-the-vault) |
| DR Vault: database and files | Healthy, and only a few seconds behind | Look at `PADR.log` on the DR Vault. **Fix it today** |
| Failed accounts | 0, or known ones | [A password change fails](../../troubleshooting/common-issues/index.md#a-password-change-fails) |

Failed accounts are only shown if your user can see their Safes.

**2. Check the services.** On each server:

```powershell
Get-Service | Where-Object DisplayName -Match 'PrivateArk|CyberArk|Cyber-Ark|Idira' |
  Select-Object DisplayName, Status, StartType
```

| Server | Must run |
|---|---|
| Vault | *PrivateArk Server*, *Logic Container* |
| DR Vault | *Disaster Recovery*. **Here, *PrivateArk Server* must be stopped** |
| CPM | *Password Manager*, *Central Policy Manager Scanner* |
| PSM | *Privileged Session Manager* |

The names start with "CyberArk" or, in new versions, with "Idira".

**3. Check the backup.** Does `PAReplicate.log` show a run without errors in the last 24 hours?

**4. Test it like a user.** Sign in with MFA, connect to a test server, and play the recording.

## Every Week

- Free space on the Vault, and on the PSM. New recordings wait on the PSM until they're in the Vault
- Accounts that the CPM doesn't manage any more: the view **Accounts disabled by CPM**. Solve the reason, then click **Resume**
- Failed sign-ins, and any use of `Administrator` or `Master`. **Someone must be able to explain each one**

## Every Month

- Who is in *Vault Admins*? Who can see passwords, and not only use them?
- Certificates of PVWA, PSM and your LDAP servers: when do they expire?
- Windows updates and the vendor's security notices for all servers
- Licenses for users, and for Remote Desktop on the PSM

## Every Three Months

- [Restore one Safe](../backup-restore/index.md#restore-one-safe)
- Can two people really get to the keys and passwords in the physical safe?

## Verify

- Your monitoring raises an alert if a part is disconnected, the DR Vault falls behind, or the backup doesn't run
- You tested this alert

## See also

- [Common issues](../../troubleshooting/common-issues/index.md)
- [Backup & Restore](../backup-restore/index.md)
- [Vendor: system health](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/systemhealth.htm)
