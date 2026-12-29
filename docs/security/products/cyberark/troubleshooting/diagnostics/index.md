---
tags:
  - security
  - troubleshooting
search:
  boost: 1.5
description: "Check a CyberArk problem step by step: services, port 1858, the DR Vault, logs of the Vault, PVWA, CPM and PSM, LDAP and RADIUS, and logs for support."
---
# CyberArk — Diagnostics

<div class="kb-summary">
Find out which part of CyberArk has the problem, without changing anything.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: down
a: "1. Is the Vault running?"
b: "2. Is the DR Vault active?"
c: "3. Does port 1858 work?"
d: "4. Read the log of the\npart that has the problem"
e: "5. Collect logs for support"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

## Before you begin

- **Access:** administrator of the CyberArk servers
- **Changes:** the commands on this page only read. Don't restart a Vault before you know which Vault is active
- **Names:** replace anything in `<angle_brackets>` with your own value

Write down the exact error, the time, and who has the problem: one account, one person, or everyone.

## 1. Is Everything Running?

On each server:

```powershell
Get-Service | Where-Object DisplayName -Match 'PrivateArk|CyberArk|Cyber-Ark|Idira' |
  Select-Object DisplayName, Status, StartType
```

The [health check page](../../operations/health-checks/index.md#run-this-routine) shows what must run where.

## 2. Which Vault Is Active?

| Main Vault | DR Vault: *PrivateArk Server* | DR Vault: *Disaster Recovery* | Meaning |
|---|---|---|---|
| Running | Stopped | Running | Normal |
| Stopped | Running | Stopped | The DR Vault took over |
| Running | Running | | **Both are active. Call support now** |
| Stopped | Stopped | | Nothing works. Read both logs |

On the DR Vault, `PADR.log` shows if and when it took over.

## 3. Does the Network Work?

From the PVWA, the CPM and the PSM, and **not** from your PC:

```powershell
Test-NetConnection -ComputerName <vault> -Port 1858
Test-NetConnection -ComputerName <dr_vault> -Port 1858
```

If the DR Vault isn't active, its port 1858 can be closed. That's normal.

From the CPM or PSM to a target:

```powershell
Test-NetConnection -ComputerName <target> -Port 22
Test-NetConnection -ComputerName <target> -Port 3389
```

## 4. Read the Log

| Part | Files | Usual folder |
|---|---|---|
| Vault | `italog.log` | `PrivateArk\Server`, or its folder *Logs* |
| DR Vault | `PADR.log` | `PrivateArk\PADR`, or its folder *Logs* |
| CPM | `pm.log`, `pm_error.log`, `PMConsole.log`, `ThirdParty\*.log` | `CyberArk\Password Manager\Logs` |
| PVWA | `PVWA.App.log`, `PVWA.Console.log`, `CyberArk.WebSession.General.log` | `LogFolder` in `web.config`. The default is `%windir%\temp` |
| PSM | `PSMConsole.log`, `<session>.Recorder.log` | `CyberArk\PSM\Logs` |

The folders can be different, because someone chose them at the installation. To read the last errors:

```powershell
Get-Content "<path>\pm_error.log" -Tail 50
```

Then look up the code in [Known issues and error codes](../known-issues.md).

## 5. Sign-In With Active Directory or RADIUS

**The Vault talks to these servers, and not the PVWA.** So a test from the PVWA doesn't tell you much.

On the Vault, PowerShell and tests can be limited by the hardening. Then use the log: `italog.log` shows if the Vault can't reach the server, or doesn't trust its certificate.

- **LDAPS** uses TCP 636. Did the certificate of the domain controller end, or did it get a new CA?
- **RADIUS** uses UDP 1812. `Test-NetConnection` only tests TCP, so it **can't** check this. Look in the log of the RADIUS server
- **SAML** doesn't use the Vault. Look at the PVWA log, and at the identity provider

Never test a sign-in with a password in a command line.

## 6. Collect Logs for Support

- **Vault:** `CAVaultManager CollectLogs`, in the *Server* folder, as an administrator
- **Other parts:** copy the files from the table in step 4
- Add the versions, the time and the exact error

Logs hold user names, server names and addresses. **Send them only through the vendor's support portal,** and delete your copies afterwards. If you find a password or a key in them, stop, and tell your security team.

## Verify

- You know which part has the problem, and since when
- Exactly one Vault is active
- You didn't change anything yet. If you did, it's written down

## See also

- [Common issues](../common-issues/index.md)
- [Known issues and error codes](../known-issues.md)
- [Escalation](../escalation/index.md)
