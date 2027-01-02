---
tags:
  - troubleshooting
  - windows
  - active-directory
description: "Active Directory has a problem? Check the domain controllers, replication, DNS, sign-in and SYSVOL in this order, and know what the errors mean."
---
# Active Directory — Diagnostics

<div class="kb-summary">
Something is wrong with the domain? Five checks, in this order. They only read.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. The domain\ncontrollers"
b: "2. Replication"
c: "3. DNS and time"
d: "4. Sign-in"
e: "5. Group Policy\nand SYSVOL"
a -> b -> c -> d -> e
```
DC means domain controller.

## Before you begin

- **Access:** an administrator of the domain, on a DC or a PC with the admin tools (RSAT)
- **Ask:** is it one person, one place or everybody? Since when? What was changed?
- **Names:** replace anything in `<angle brackets>` with your own value

!!! danger "Don't restore or remove a DC just to try something"
    The change goes to all other DCs. First find out which DCs are healthy.

## 1. The Domain Controllers

```cmd
:: Shows only errors. No output is good
dcdiag /s:<dc> /q
:: All DCs of the forest. This can take long
dcdiag /e /q
:: Who has the five special roles?
netdom query fsmo
```

## 2. Replication

```cmd
repadmin /replsummary
repadmin /showrepl * /errorsonly
```

- **Everything fails to one DC:** look at that DC, its network and its DNS
- **The error number** tells you what to do: [the list](common-issues.md#replication-fails)
- Between two places, changes can take as long as the site link says. By default that's **180 minutes**

## 3. DNS and Time

```cmd
nslookup -type=SRV _ldap._tcp.dc._msdcs.<domain>
dcdiag /s:<dc> /test:dns
w32tm /monitor
```

Every DC must be in the list, and no old one. The time may be wrong by **5 minutes at most**. Otherwise Kerberos fails.

## 4. Sign-In

**On the computer with the problem:**

```cmd
:: Does it still trust the domain?
nltest /sc_verify:<domain>
:: Which DC does it use?
nltest /dsgetdc:<domain>
:: Its Kerberos tickets
klist
```

**On the DC,** in the Security log:

| Event | Means |
|---|---|
| 4771 | wrong password or wrong time, with Kerberos |
| 4776 | check of a password with NTLM. Look at the error code |
| 4740 | an account was locked. It shows **from which computer** |
| 4625 | a failed sign-in. It's in the log of the computer where it happened, **with any method** |

```powershell
Get-WinEvent -FilterHashtable @{ LogName = 'Security'; Id = 4740, 4771 } -MaxEvents 30 |
  Format-List TimeCreated, Id, Message
```

## 5. Group Policy and SYSVOL

```cmd
:: On the PC: which policies were used, and why not the others?
gpresult /h %TEMP%\gp.html /f
:: On each DC: SYSVOL and NETLOGON must both be there
net share
:: Files that still wait, from one DC to the other
dfsrdiag backlog /rgname:"Domain System Volume" /rfname:"SYSVOL Share" /smem:<dc1> /rmem:<dc2>
```

In the log **DFS Replication** on each DC:

- **2213:** it stopped after a crash. The text of the event says how to go on
- **4012:** it was away for too long, more than 60 days by default. Follow [Microsoft's steps](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/troubleshoot-missing-sysvol-and-netlogon-shares)

!!! danger "Don't reset SYSVOL without a copy"
    Copy the folder SYSVOL from **every** DC first. With the wrong DC as the source, all policies can be lost.

??? info "Events in the log "Directory Service""

    You find it under **Applications and Services Logs**, not under Windows Logs.

    | Event | Means |
    |---|---|
    | 1311 | sites or links don't fit together, or a DC is missing |
    | 1925 | no connection to another DC, often DNS |
    | 1988 | the other DC still has an object that was deleted here |
    | 1864 | other DCs haven't been heard from. The text says for how long |
    | 2042 | too long without replication. Don't force it. See [8614](common-issues.md#replication-fails) |

## Verify resolution

- `dcdiag /e /q` shows nothing that matters
- `repadmin /replsummary` shows no fails
- The person can sign in, **also after a restart of the PC**

Sources: [Error 8453](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/replication-error-8453), [SYSVOL](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/troubleshoot-missing-sysvol-and-netlogon-shares).

## See also

- [Active Directory — Common Issues](common-issues.md)
- [Active Directory — Escalation](escalation.md): what to collect
