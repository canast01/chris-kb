---
tags:
  - networking
description: "LDAP binds explained: simple bind, Kerberos and anonymous, which one is safe, how to set up a service account, and how to find old clients."
---
# LDAP Binds

<div class="kb-summary">
A bind is the sign-in to the directory. Use Kerberos where you can, and a simple bind only inside TLS.

*Applies to: Active Directory (Windows Server 2019 to 2025) · OpenLDAP clients*
</div>

```d2
direction: right

s: "Simple bind\nname + password"
k: "Kerberos bind\nticket, no password sent"
a: "Anonymous\nno sign-in"
t: "Inside TLS?" {shape: diamond}
ok: "Safe to use"
no: "Password is readable\non the network"
r: "Only server information\nin Active Directory"

s -> t
t -> ok: "Yes"
t -> no: "No"
k -> ok: "with signing or TLS"
a -> r
```

## Types

| Type | How it signs in | Use it for |
|---|---|---|
| Simple | Name and password as readable text | Applications without Kerberos, **only** inside TLS |
| SASL with Kerberos (GSSAPI) | A Kerberos ticket | Servers that belong to the domain |
| SASL with NTLM | Challenge and response | Nothing new. It's outdated |
| SASL with DIGEST-MD5 | A hash of the password | Nothing new. It's outdated |
| Anonymous | Nothing | Reading the root DSE |

Active Directory accepts three forms of the name in a simple bind: the DN, `user@domain`, and `DOMAIN\user`. `user@domain` keeps working when somebody moves the account to another OU.

## Simple bind

```bash
ldapsearch -x -H ldaps://dc01.corp.example.com \
  -D "svc-ldap@corp.example.com" -W \
  -b "DC=corp,DC=example,DC=com" "(sAMAccountName=jsmith)" cn mail
```

!!! danger "Don't write the password on the command line"
    With `-w <password>`, it lands in the shell history and other users can see it in the process list. Use `-W` to be asked for it. In a script, use `-y <file>`, with a file that only the script's user can read. The file must not end with a line break, because it would count as part of the password.

## Kerberos bind

```bash
kinit jsmith@CORP.EXAMPLE.COM
klist
ldapsearch -Y GSSAPI -H ldap://dc01.corp.example.com \
  -b "DC=corp,DC=example,DC=com" "(sAMAccountName=jsmith)" cn
```

Use the full server name, not the IP address, or Kerberos finds no ticket for it. The clocks may differ by at most 5 minutes by default.

## Service account

1. Create one account for each application. Then you can change or block one without touching the others.
2. Give it no extra rights. Every domain account can already read most of the directory.
3. Use a long random password from your password store, and plan how to change it.
4. Deny interactive sign-in for it.
5. If the application runs on Windows and supports it, use a **group managed service account**. Windows changes its password by itself.

```powershell
New-ADUser -Name "svc-ldap" -SamAccountName "svc-ldap" `
  -UserPrincipalName "svc-ldap@corp.example.com" `
  -Path "OU=Service Accounts,DC=corp,DC=example,DC=com" `
  -AccountPassword (Read-Host -AsSecureString "Password") `
  -Description "LDAP lookups for <application>" -Enabled $true
```

If the password expires, the application stops working on that day. So either put the date in your calendar, or use a managed account.

## Anonymous access

By default, Active Directory answers anonymous clients only with the root DSE. Everything else needs a sign-in. Test it:

```bash
ldapsearch -x -H ldaps://dc01.corp.example.com -b "DC=corp,DC=example,DC=com" "(objectClass=user)" dn
```

You should get an "Operations error" with the note that a successful bind must be completed first. If you see users, somebody has opened the directory. This is controlled by the seventh character of the **attribute** `dSHeuristics` in the configuration partition. It isn't a registry value.

```powershell
$cfg = (Get-ADRootDSE).configurationNamingContext
Get-ADObject "CN=Directory Service,CN=Windows NT,CN=Services,$cfg" -Properties dSHeuristics
```

A `2` in the seventh position allows anonymous access.

## Find clients with unsafe binds

Do this before you [require signing](../tls/index.md#signing). Event **2887** in the log "Directory Service" counts them once a day. For the name and address of each client, turn on more detail for a short time:

```powershell
$key = "HKLM:\SYSTEM\CurrentControlSet\Services\NTDS\Diagnostics"
Set-ItemProperty $key -Name "16 LDAP Interface Events" -Value 2

# Some hours later: one event for each unsafe bind
Get-WinEvent -FilterHashtable @{LogName="Directory Service"; Id=2889} -MaxEvents 50 |
  Select-Object TimeCreated, Message

# Turn it off again
Set-ItemProperty $key -Name "16 LDAP Interface Events" -Value 0
```

Repeat this on **every** domain controller, because each one only logs its own clients.

## Sources

- [Microsoft: LDAP signing overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/ldap-signing)
- [Microsoft: Configure LDAP signing](https://learn.microsoft.com/en-us/windows-server/identity/manage-ldap-signing-group-policy)
- [OpenLDAP: ldapsearch](https://www.openldap.org/software/man.cgi?query=ldapsearch)

## See also

- [LDAP over TLS](../tls/index.md)
- [LDAP Troubleshooting](../troubleshooting/index.md)
