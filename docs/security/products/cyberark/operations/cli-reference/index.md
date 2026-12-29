---
tags:
  - operations
  - security
description: "Use the CyberArk REST API with the psPAS PowerShell module: sign in, find accounts, verify, change and reconcile passwords, and Vault server tools."
---
# CyberArk CLI Reference

<div class="kb-summary">
Commands to work with CyberArk from PowerShell, and the tools on the servers.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: right
p: "psPAS\n(PowerShell)"
a: "REST API"
v: "Vault"
p -> a: "HTTPS"
a -> v: "1858"
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

## Before you begin

- **Access:** a CyberArk user with only the Safe rights that you need
- **Changes:** the tables say which commands change something
- **Names:** replace anything in `<angle_brackets>` with your own value

[psPAS](https://pspas.pspete.dev/) is a free PowerShell module. It isn't made by the vendor, but it's widely used. Test it, and use a fixed version for scripts.

## Sign In and Out

```powershell
Install-Module psPAS -Scope CurrentUser
New-PASSession -BaseURI "https://<pvwa>" -Credential (Get-Credential) -type LDAP
```

- For users that exist only in CyberArk, use `-type CyberArk`. For RADIUS, use `-type RADIUS`
- **Always sign out** at the end. Open sessions use up the Vault's resources:

```powershell
Close-PASSession
```

- Don't use `-SkipCertificateCheck`. Install your company's CA certificate instead

## Look

```powershell
Get-PASAccount -search "<name>" | Select-Object id, name, userName, address, safeName
Get-PASAccount -safeName "<safe>"
Get-PASAccount -savedFilter FailedChange
Get-PASSafe | Select-Object safeName, managingCPM
Get-PASSafeMember -SafeName "<safe>"
Get-PASComponentDetail -ComponentID CPM
Get-PASAccountActivity -AccountID <id>
```

The component names are `PVWA`, `CPM`, `SessionManagement` (that's the PSM) and `AIM`.

You only see what your user may see. **An empty list doesn't prove that nothing exists.**

## Work With a Password

| Command | What it does | Changes something? |
|---|---|---|
| `Invoke-PASCPMOperation -AccountID <id> -VerifyTask` | Checks if the password still works | No |
| `Invoke-PASCPMOperation -AccountID <id> -ChangeTask` | Sets a new random password | **Yes, on the target system** |
| `Invoke-PASCPMOperation -AccountID <id> -ReconcileTask` | Resets it with another account | **Yes, on the target system** |
| `Get-PASAccountPassword -AccountID <id> -Reason "<why>"` | Shows the password. It's written to the log | No |
| `Enable-PASCPMAutoManagement -AccountID <id>` | Lets the CPM manage it again | **Yes** |

- These commands only **mark** the account. The CPM does the work some minutes later. Look at the account again to see if it worked
- Some accounts are in a group and share one password. Then use `-ChangeEntireGroup $true`, or the others stop working

## The REST API

Other tools can use the same functions. The address starts with `https://<pvwa>/PasswordVault/API`.

| Task | Call |
|---|---|
| Sign in | `POST /auth/LDAP/Logon`, or `/auth/Cyberark/Logon` |
| Sign out | `POST /Auth/Logoff` |
| Find accounts | `GET /Accounts?search=<text>` |
| Verify | `POST /Accounts/<id>/Verify/` |
| Change | `POST /Accounts/<id>/Change/` |
| Reconcile | `POST /Accounts/<id>/Reconcile/` |

- Signing in gives you a token. Send it in the header `Authorization` with each call
- Sign in once, and use the token for all calls. Many sign-ins slow the Vault down
- Never put a password or a token in a command line. Others can see it in the history and in the process list

## Tools on the Servers

| Tool | Where | Use |
|---|---|---|
| PrivateArk Client | Vault, or an admin computer | Users, stations, and Safes when the website is down |
| `CAVaultManager CollectLogs` | Vault | Collects the logs for support |
| `CreateCredFile` | CPM, PVWA, PSM, backup server | Makes a new credential file. See [Common issues](../../troubleshooting/common-issues/index.md#a-part-cannot-sign-in-to-the-vault) |
| `PAReplicate`, `PARestore` | Backup server | [Backup and restore](../backup-restore/index.md) |
| `PACLI` | An admin computer | Old. Use the REST API for new scripts |

## See also

- [Scripts](../scripts/index.md)
- [psPAS: all commands](https://pspas.pspete.dev/commands/)
- [Vendor: REST API](https://docs.cyberark.com/pam-self-hosted/latest/en/content/webservices/implementing%20privileged%20account%20security%20web%20services%20.htm)
