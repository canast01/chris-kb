---
tags:
  - security
  - troubleshooting
search:
  boost: 1.5
description: "Find out why a sign-in fails: account state, lockouts, Kerberos and LDAP error codes, clocks, certificates and MFA."
---
# Authentication Failures

<div class="kb-summary">
How to find out why a sign-in fails, and what the Kerberos and LDAP error codes mean.

*Applies to: Active Directory on Windows Server 2016 and later, and applications that sign in with Kerberos, LDAP, certificates or MFA*
</div>

## Before you begin

- **Write down:** the exact error, the time, the user, the computer and the application
- **Ask who is affected:** one user, one computer, one application, one site or everyone
- **Safe steps:** almost everything here only reads. Steps that change something say so
- **Many accounts failing or locked at once?** Call the security team first. It may be an attack

## Where to Start

```d2
direction: down
a: "Who can't sign in?" {shape: diamond}
b: "One user"
c: "One application or server"
d: "Everyone at one site"
e: "Everyone"
b1: "Check the account:\nlocked, disabled, expired"
c1: "Check its LDAP account, SPN,\ncertificate and clock"
d1: "Check DNS, network and\nthe local domain controller"
e1: "Major incident. Check the domain\ncontrollers, DNS and recent changes"
a -> b
a -> c
a -> d
a -> e
b -> b1
c -> c1
d -> d1
e -> e1
```

| What you see | Likely area | Go to |
|---|---|---|
| Unknown user name or wrong password | Account | [Check the account](#check-the-account) |
| Account is locked out | Account | [Account Unlock Runbook](../../operations/runbooks/account-unlock/index.md) |
| No logon servers available | DNS or network | [Check the domain controller](#check-the-domain-controller) |
| `KRB_AP_ERR_SKEW` | Clock | [Check the clock](#check-the-clock) |
| `KDC_ERR_S_PRINCIPAL_UNKNOWN` or `KRB_AP_ERR_MODIFIED` | Service name (SPN) | [Check the service name](#check-the-service-name) |
| `KDC_ERR_ETYPE_NOSUPP` | Encryption type | [RC4 is blocked](#rc4-is-blocked) |
| LDAP error 49 | LDAP account | [LDAP errors](#ldap-errors) |
| Certificate expired or can't be checked | Certificate | [Certificates](#certificates) |
| MFA prompt doesn't arrive | MFA service or phone | [MFA](../../mfa/index.md) |

## Check the Account

```powershell
Get-ADUser -Identity <username> -Properties LockedOut, Enabled, PasswordExpired, PasswordLastSet, AccountExpirationDate, LastBadPasswordAttempt |
  Select-Object SamAccountName, LockedOut, Enabled, PasswordExpired, PasswordLastSet, AccountExpirationDate, LastBadPasswordAttempt
```

These events in the Security log tell you more:

| Event | Where | Meaning |
|---|---|---|
| 4625 | The computer the user tried to sign in to | A sign-in failed. The Status and Sub Status codes say why |
| 4771 | Domain controller | Kerberos sign-in failed. Shows the client's IP address |
| 4776 | Domain controller | An NTLM password check. Shows the workstation name |
| 4740 | Domain controller | An account was locked. The [unlock runbook](../../operations/runbooks/account-unlock/index.md) has a script that lists the caller |

## Check the Domain Controller

Run these on the computer that can't sign in:

```powershell
nltest /dsgetdc:corp.example.com
Resolve-DnsName -Type SRV _ldap._tcp.dc._msdcs.corp.example.com
Test-NetConnection dc01.corp.example.com -Port 88
Test-NetConnection dc01.corp.example.com -Port 389
```

The computer must use the company DNS servers, not a public one. The full list of ports is in [Active Directory Ports](../../../compute/windows-server/active-directory/architecture/ports.md).

## Check the Clock

By default, Kerberos fails when two clocks differ by more than 5 minutes.

```powershell
w32tm /query /source
w32tm /stripchart /computer:dc01.corp.example.com /samples:5 /dataonly
```

If the clock is wrong, find out **why** first. `w32tm /resync` then corrects it, and that is a change: a clock jump can upset databases and clusters, so ask the application owner first.

By default, time flows like this:

```d2
direction: down
a: "Outside time source"
b: "Domain controller with the PDC emulator role,\nin the forest root domain"
c: "Other domain controllers"
d: "Servers and PCs in the domain"
a -> b
b -> c
c -> d
```

Give each virtual machine one time source. For domain controllers, Microsoft advises against also taking time from the virtualization host.

## Check the Service Name

Kerberos finds a service by its name, called an SPN. It must belong to exactly one account.

```powershell
setspn -L <service-account>
setspn -Q HTTP/app01.corp.example.com
setspn -X
klist
```

`setspn -X` looks for duplicates. If it finds one, ask the owners of **both** accounts before you remove anything: removing the wrong one stops that service.

## Kerberos Error Codes

These are the codes in events 4768, 4769 and 4771.

| Code | Name | Meaning | Look at |
|---|---|---|---|
| `0x6` | `KDC_ERR_C_PRINCIPAL_UNKNOWN` | The user doesn't exist here | Spelling, or the wrong domain |
| `0x7` | `KDC_ERR_S_PRINCIPAL_UNKNOWN` | The service name isn't known | Missing SPN |
| `0xD` | `KDC_ERR_BADOPTION` | The request asked for something not allowed | Often harmless. Matters when delegation fails |
| `0xE` | `KDC_ERR_ETYPE_NOSUPP` | No encryption type in common | RC4 and AES settings |
| `0x12` | `KDC_ERR_CLIENT_REVOKED` | The account can't be used | Locked, disabled or expired |
| `0x17` | `KDC_ERR_KEY_EXPIRED` | The password has expired | Change the password |
| `0x18` | `KDC_ERR_PREAUTH_FAILED` | Wrong password | Typing, or an old saved password |
| `0x19` | `KDC_ERR_PREAUTH_REQUIRED` | Normal first step | Nothing. Ignore it |
| `0x20` | `KRB_AP_ERR_TKT_EXPIRED` | The ticket is too old | Normal at times. A new ticket is requested |
| `0x25` | `KRB_AP_ERR_SKEW` | The clocks differ too much | Time on both computers |
| `0x29` | `KRB_AP_ERR_MODIFIED` | The service couldn't read the ticket | SPN on the wrong account, or DNS pointing to the wrong server |

## RC4 Is Blocked

Did an older system stop signing in during 2026? Microsoft changed Kerberos in Windows updates for CVE-2026-20833:

| Date | What changed on domain controllers |
|---|---|
| January 2026 | New warnings in the log |
| April 2026 | AES became the default. You could still go back |
| July 2026 | The way back was removed |

Accounts without an encryption setting now need AES. Old appliances, old Linux systems and service accounts with very old passwords can fail.

1. Look for `0xE` in event 4769 on the domain controllers.
2. Check the account and when its password was set:

```powershell
Get-ADUser <service-account> -Properties msDS-SupportedEncryptionTypes, PasswordLastSet |
  Select-Object SamAccountName, msDS-SupportedEncryptionTypes, PasswordLastSet
```

3. The right fix is to make the application use AES. That can mean a software update, a new keytab file or a password change, so plan it with the owner.
4. Allowing RC4 again on one account is a last resort that weakens security. Get the security team's approval, and set an end date.

## LDAP Errors

Test with the application's own LDAP account. `-W` asks for the password, so it doesn't show in the history or the process list:

```bash
ldapsearch -x -H ldaps://dc01.corp.example.com:636 \
  -D "svc-app-ldap@corp.example.com" -W \
  -b "DC=corp,DC=example,DC=com" "(sAMAccountName=jsmith)" dn
```

| Result | Meaning |
|---|---|
| 0 | It worked. If no user is listed, the search base or filter is wrong |
| 1, "a successful bind must be completed" | You searched without signing in. Active Directory doesn't allow that by default |
| 8, strong authentication required | The domain controller wants signing or LDAPS |
| 32 | The search base doesn't exist |
| 49 | Sign-in refused. The `data` code in the message says why |
| Can't contact LDAP server | Network, port or certificate. Check the certificate too, not only the port |

The `data` code after error 49 is a Windows error number:

| Code | Meaning |
|---|---|
| `525` | The user doesn't exist |
| `52e` | Wrong user name or password |
| `530` | Not allowed to sign in at this time |
| `531` | Not allowed to sign in from this computer |
| `532` | The password has expired |
| `533` | The account is disabled |
| `701` | The account has expired |
| `773` | The user must change the password first |
| `775` | The account is locked |

## Certificates

```bash
# Who is it for, who issued it, and when does it end?
openssl x509 -in client.crt -noout -subject -issuer -dates

# Is it allowed for signing in? Look for "TLS Web Client Authentication"
openssl x509 -in client.crt -noout -ext extendedKeyUsage

# Does the chain check out?
openssl verify -CAfile root-ca.pem -untrusted intermediate.pem client.crt

# What does a domain controller show on the LDAPS port?
openssl s_client -connect dc01.corp.example.com:636 -servername dc01.corp.example.com </dev/null 2>/dev/null |
  openssl x509 -noout -subject -issuer -dates
```

On Windows, this checks the chain **and** whether the revocation lists can be reached:

```powershell
certutil -verify -urlfetch client.cer
```

If the revocation list can't be reached, fix the path to it. Don't turn the check off: that would also accept certificates that were cancelled.

## When to Ask for Help

Call the Active Directory or identity team when:

- domain controllers can't be reached from more than one site
- many accounts are locked, or many failures come from one address. Call the security team as well
- sign-ins broke for many people after a Windows update or a certificate change
- the certificate authority is down, or its revocation list has expired

Give them the exact error, the times, the event numbers with their codes, and what changed recently.

## Verify

- [ ] The same user can sign in to the same application, more than once
- [ ] No new failure events for that user on the domain controllers
- [ ] Anything you changed for testing is back to normal
- [ ] The ticket shows the cause, not only the fix

## See also

- [Account Unlock Runbook](../../operations/runbooks/account-unlock/index.md)
- [Active Directory Diagnostics](../../../compute/windows-server/active-directory/troubleshooting/diagnostics.md)
- [Security Known Issues](../known-issues.md)
- [Security Troubleshooting](../index.md)
