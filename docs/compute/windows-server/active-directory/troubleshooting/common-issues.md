---
tags:
  - windows
  - troubleshooting
description: "Fix common Active Directory problems: replication, logins, Kerberos, time, DNS, Group Policy, lockouts and trust errors."
---
# Active Directory — Common Issues

<div class="kb-summary">
The most common Active Directory problems, how to find the cause, and the safest fix first.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
q: "How many people have the problem?" {shape: diamond}
a: "Check the account"
b: "Check that site's DC and network"
c: "Check DNS, time and replication"
q -> a: "One"
q -> b: "One site"
q -> c: "Everyone"
```

DC means domain controller.

!!! note "What was checked"
    The facts come from [Microsoft's Active Directory documentation](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview). Nothing here was run on a production domain.

## Before you begin

- **Access:** a DC administrator for most steps
- **Changes:** most steps only read. Get approval, and agree on a time, before you change anything
- **Names:** replace anything in `<angle brackets>` with your own value

!!! warning "Before you try a big fix"
    Restarting, demoting or restoring a DC can make things worse. Check replication on the other DCs first, and save the event logs.

## Check These First

Most AD problems come from **DNS**, **time** or the **network**:

```cmd
dcdiag /s:<dc> /q
repadmin /replsummary
nslookup -type=SRV _ldap._tcp.dc._msdcs.<domain>
w32tm /monitor
```

## Replication Fails

```cmd
repadmin /showrepl * /errorsonly
```

| Error | Meaning | Look at |
|---|---|---|
| 1722 | The other DC can't be reached | Firewall, network, or the DC is off |
| 8524 | DNS can't find the other DC | [DNS](#computers-cant-find-the-domain) |
| 5 or 8453 | Access denied | Time, the DC's own password, and permissions |
| -2146893022 | The Kerberos name or password is wrong | The section below |
| 8606 | A deleted object came back from a DC | [Microsoft's steps](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/replication-error-8606). Don't guess |
| 8614 | No replication for too long | The section below |

After a fix, test it with `repadmin /syncall <dc> /AdeP`.

**For -2146893022**, first check that DNS gives the right IP address for both DCs. If it does, a DC may have an old password. On the DC with the problem:

1. Stop the **Kerberos Key Distribution Center** service, and set it to **Manual**
2. Reset its password. For the server, use the DC with the PDC emulator role:

    ```cmd
    netdom resetpwd /server:<pdc> /userd:<DOMAIN>\<admin> /passwordd:*
    ```

3. Restart the DC, set the service back to **Automatic**, and start it

See [Microsoft's article](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/replication-error-2146893022) if that doesn't help.

**For 8614**, the DC was away for longer than the tombstone lifetime. The safest fix is usually to [remove it](../operations/procedures.md#remove-a-dc-that-is-gone) and build a new one. Changes made only on that DC are lost. Don't force it to replicate with a registry key before you've followed [Microsoft's steps](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/replication-error-8614).

## Computers Can't Find the Domain

1. Check that the computer uses **only your DCs** for DNS: `ipconfig /all`
2. Ask for the DC records:

    ```cmd
    nslookup -type=SRV _ldap._tcp.dc._msdcs.<domain>
    ```

3. If a DC is missing, make it register again. On that DC:

    ```cmd
    ipconfig /registerdns
    nltest /dsregdns
    ```

4. If an old DC is listed, [clean it up](../operations/procedures.md#remove-a-dc-that-is-gone)

## Kerberos Fails

| Sign | Likely cause |
|---|---|
| `KRB_AP_ERR_SKEW` | The clocks are more than 5 minutes apart |
| `KRB_AP_ERR_MODIFIED` | The SPN is on the wrong account, or the service has an old password |
| `KDC_ERR_S_PRINCIPAL_UNKNOWN` | The SPN is missing, or there are two |
| `encryption type requested is not supported` | The account still needs [RC4](../security/encryption.md#kerberos-and-rc4) |

Check the SPNs:

```cmd
setspn -X
setspn -Q <service>/<server>
setspn -L <DOMAIN>\<account>
```

`-X` finds duplicates. To add a missing one, use `setspn -S`, because it checks for duplicates first. Then clear old tickets with `klist purge`, and try again.

## The Time Is Wrong

1. See where each DC gets its time: `w32tm /monitor`
2. Check the source on the DC with the PDC emulator role: `w32tm /query /source`
3. If it says `Local CMOS Clock` or `Free-running System Clock`, [set its time source](../operations/procedures.md#set-the-time-source)
4. On other computers, go back to the normal order:

    ```cmd
    w32tm /config /syncfromflags:domhier /update
    w32tm /resync
    ```

5. For virtual machines, check that the host doesn't change the time

**Don't make a large time jump on a DC.** It can stop replication. Ask for help first.

## An Account Keeps Locking

1. Find the computer that sends the wrong password. Use the [lockout script](../operations/scripts.md#where-an-account-gets-locked)
2. On that computer, look for:
    - services and scheduled tasks with that account
    - saved passwords in **Credential Manager**
    - old Remote Desktop sessions and mapped drives
3. If the name is empty or is a mail or VPN server, check the person's phone
4. Fix the old password, then unlock: `Unlock-ADAccount <user>`

If many accounts lock at once, it may be an **attack**. Tell your security team.

## The Trust Relationship Failed

The computer's own password no longer matches the one in AD, often after an old snapshot was restored.

1. Log in with a **local** administrator account
2. Test, then repair:

    ```powershell
    Test-ComputerSecureChannel -Verbose
    Test-ComputerSecureChannel -Repair -Credential (Get-Credential)
    ```

3. If it says `True` but logins still fail, check DNS and time

**Don't use this on a DC.** Its result is wrong there. Use the steps for error -2146893022 instead.

## Group Policy Doesn't Apply

1. On the computer, run `gpresult /h <file>.html`. It shows what was skipped, and why
2. Check that `\\<domain>\SYSVOL` opens
3. Check the links, the filters, and that `Authenticated Users` or `Domain Computers` can **read** the policy
4. If only one DC has old files, look at its **DFS Replication** log

| Event | Meaning |
|---|---|
| 2213 | Paused after a hard shutdown. The event itself tells you the command to continue |
| 4012 | Stopped for too long. This DC needs a fresh copy |
| 4614 without 4604 | Still waiting for its first copy |

To give **one** DC a fresh copy, follow the **non-authoritative** steps in [Microsoft's article](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/force-authoritative-non-authoritative-synchronization). Back up `SYSVOL` first. The authoritative steps change **every** DC, so use them only if all of them are broken.

## Verify

- `repadmin /replsummary` shows no failures, and `dcdiag /e /q` is quiet
- The person who reported the problem can work again
- You wrote down the cause, not only the fix

## See also

- [Active Directory — Health checks](../operations/health-checks.md)
- [Active Directory — Diagnostics](diagnostics.md)
- [Replication errors (microsoft.com)](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/common-active-directory-replication-errors)
