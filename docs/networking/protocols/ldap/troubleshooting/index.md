---
tags:
  - networking
  - troubleshooting
search:
  boost: 1.5
description: "Find LDAP problems step by step: name, port, certificate, sign-in and search, with the exact meaning of error 49 in Active Directory."
---
# LDAP Troubleshooting

<div class="kb-summary">
Check in this order: name, port, certificate, sign-in, search. The first step that fails is your problem.

*Applies to: Active Directory · OpenLDAP · Linux clients*
</div>

## Before you begin

- **Who is affected?** One user means the account. Everyone in one application means the service account or the certificate. All applications mean the domain controller.
- **Collect:** the exact error with its number, the time, and the server name in the application's settings.
- **Don't test passwords again and again.** You can lock the account, and then every application that uses it stops.

---

## Find the step

```d2
direction: down

n: "Does the server\nname resolve?" {shape: diamond}
n1: "DNS"
p: "Is the port open?" {shape: diamond}
p1: "Firewall, or\nserver is down"
c: "Is the certificate valid?" {shape: diamond}
c1: "Expired, wrong name,\nor CA not trusted"
b: "Does the service\naccount sign in?" {shape: diamond}
b1: "Read the code\nafter 'data'"
s: "Is the user found?" {shape: diamond}
s1: "Base DN, filter\nor permissions"
u: "Look at the user:\nlocked, expired, group"

n -> n1: "No"
n -> p: "Yes"
p -> p1: "No"
p -> c: "Yes"
c -> c1: "No"
c -> b: "Yes"
b -> b1: "No"
b -> s: "Yes"
s -> s1: "No"
s -> u: "Yes"
```

Run the tests **on the application server**, with the same server name as in its settings:

```bash
getent hosts dc01.corp.example.com
nc -zv dc01.corp.example.com 636
openssl s_client -connect dc01.corp.example.com:636 -servername dc01.corp.example.com \
  -verify_hostname dc01.corp.example.com </dev/null 2>&1 | grep -i verif
ldapsearch -x -H ldaps://dc01.corp.example.com -D "svc-ldap@corp.example.com" -W \
  -b "DC=corp,DC=example,DC=com" "(sAMAccountName=jsmith)" dn
```

## Error 49: read the code after "data"

Active Directory answers every failed sign-in with error 49. The real reason is in the text, for example `AcceptSecurityContext error, data 52e`:

| Code | Meaning | What to do |
|---|---|---|
| `525` | User not found | Check the name and its form |
| `52e` | Wrong password | Check the password in the application |
| `530` | Not allowed at this time | Logon hours of the account |
| `531` | Not allowed from this computer | "Log on to" list of the account |
| `532` | Password expired | Change it |
| `533` | Account is disabled | Find out why before you enable it |
| `701` | Account has expired | Check the end date |
| `773` | Password must be changed at next logon | Change it once |
| `775` | Account is locked | Find the source of the wrong passwords first |

```powershell
Get-ADUser svc-ldap -Properties LockedOut, PasswordExpired, PasswordLastSet, AccountExpirationDate, Enabled

# Where do the wrong passwords come from? Run it on the PDC emulator
Get-WinEvent -FilterHashtable @{LogName="Security"; Id=4740} -MaxEvents 10 | Format-List TimeCreated, Message
```

## Other errors

| Error | Meaning | What to do |
|---|---|---|
| 4 Size limit exceeded | More than 1,000 results | [Use pages](../queries/index.md#large-results) |
| 8 Stronger authentication required | The server wants signing or TLS | Use 636. See [signing](../tls/index.md#signing) |
| 10 Referral | The object is in another domain | Correct the base DN, or use the [global catalog](../ports/index.md#global-catalog) |
| 13 Confidentiality required | OpenLDAP wants TLS | Use 636 or StartTLS |
| 32 No such object | The base DN is wrong | Copy it from `defaultNamingContext` |
| -1 Can't contact LDAP server | Name, port, **or** certificate | Add `-d 1` to `ldapsearch` and read the TLS lines |

## Search from the domain root

If a search starts at the root of the domain, Active Directory also returns references to other partitions, such as `ForestDnsZones`. `ldapsearch` only prints them. Some applications follow them and become very slow, or hang if those servers can't be reached. Turn off "follow referrals" there, or start in an OU.

## With a graphical tool

`ldp.exe` is part of the AD tools (RSAT) on Windows:

1. **Connection > Connect**: server name, port 636, and select **SSL**.
2. **Connection > Bind**: sign in.
3. **Browse > Search**: enter base DN and filter.

---

## Verify resolution

- Sign in to the application as a normal user, not only with the service account.
- Test with the second domain controller too.
- If you raised the logging level, set it back to 0.

## Sources

- [Broadcom: Common Active Directory LDAP bind errors](https://knowledge.broadcom.com/external/article/51487/common-active-directory-ldap-bind-errors.html)
- [Symas: LDAP return codes](https://kb.symas.com/troubleshooting/ldap-return-codes)

## See also

- [LDAP — Known Issues](known-issues.md)
- [LDAP over TLS](../tls/index.md)
