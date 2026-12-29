---
tags:
  - troubleshooting
  - powershell
  - automation
  - known-issues
description: "PowerShell and WinRM error messages with their cause and a safe fix: login, connection, execution policy, modules, web calls and versions."
---
# PowerShell / PowerShell Remoting — Known Issues and Error Codes

<div class="kb-summary">
Look up an error message, and find its cause and a safe fix.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1 where noted*
</div>

```d2
direction: down
m: "Error message"
c: "Connection"
l: "Login"
s: "Script or module"
w: "Web call"
m -> c
m -> l
m -> s
m -> w
```

!!! note "What was checked"
    The facts come from [Microsoft's PowerShell documentation](https://learn.microsoft.com/en-us/powershell/), read in December 2026. The commands and scripts were **not run**. Test them on a test server first.

## Before you begin

- **Access:** your own account for looking. Some fixes need an administrator
- **Changes:** most steps only read. Get approval, and agree on a time, before you change anything
- **Names:** replace anything in `<angle_brackets>` with your own value

!!! tip "Read the message in English"
    Search engines and Microsoft's pages know the English text best. The code, such as `0x80090322`, is the same in every language.

## Connection

| Message | Cause | Fix |
|---|---|---|
| `WinRM cannot complete the operation` | Wrong name, a firewall, or WinRM isn't running | [Test step by step](common-issues/index.md#you-cant-connect-to-a-server) |
| `The connection to the remote host was refused` | WinRM doesn't listen on this port | On the server: `winrm enumerate winrm/config/listener` |
| `The SSL certificate ... unknown certificate authority` | Your computer doesn't know the CA | Install the CA certificate. Don't skip the check |
| `The SSL certificate contains a common name (CN) that does not match` | You used another name than the one in the certificate | Connect with the full name |

## Login

| Message or code | Cause | Fix |
|---|---|---|
| `Access is denied` when you connect | No rights on this server | Get into *Remote Management Users* or use a [JEA endpoint](../security/access-control/index.md) |
| `Access is denied` for a local account that is an administrator | Windows limits local accounts over the network | Use a domain account. Don't turn off this protection |
| `Access is denied` for a second server | The second hop | See [The Second Hop](../security/authentication/index.md#the-second-hop) |
| `... must be added to the TrustedHosts configuration setting` | An IP address, or no common domain | Use the name, or [HTTPS](../operations/procedures/index.md#remoting-over-https) |
| `0x80090322` | Kerberos found another account for this server name | `setspn -Q HTTP/<server>`: is it on a service account? [Microsoft explains the fix](https://learn.microsoft.com/en-us/windows-server/manage/windows-admin-center/support/known-issues#windows-remote-management-errors) |
| `0x8009030e` | No usable login, often outside a domain | Give an account with `-Credential` |

## Scripts and Modules

| Message | Cause | Fix |
|---|---|---|
| `running scripts is disabled on this system` | The execution policy | See [Common issues](common-issues/index.md#a-script-doesnt-start) |
| `The specified module ... was not loaded because no valid module file was found` | Not installed for this version or this account | See [A Module Is Missing](common-issues/index.md#a-module-is-missing) |
| `Could not load file or assembly` | Two modules bring different versions of the same file | Open a new window, and load only one of them. Or change the order |
| `Cannot invoke method. Method invocation is supported only on core types in this language mode` | App Control limits this script | [Get the script approved](../security/hardening/index.md#allow-only-approved-scripts) |
| `Cannot find an overload` | Wrong type or number of values | Look at the types with `Get-Member` |
| `Get-WmiObject is not recognized` | It isn't in version 7 | Use `Get-CimInstance` |

## Web Calls

| Message | Cause | Fix |
|---|---|---|
| `Could not create SSL/TLS secure channel` | Often 5.1 without TLS 1.2 | [Turn it on for .NET](https://learn.microsoft.com/en-us/dotnet/framework/network-programming/tls) |
| `The remote certificate is invalid` | Unknown CA, wrong name, or it has ended | Fix the certificate or install the CA. Don't skip the check |
| `401` | Not logged in, or the token has ended | Get a new token |
| `403` | Logged in, but without the right | Ask for the right |
| `429` | Too many calls | Wait, and do fewer at a time |

## Versions

| What you see | Why |
|---|---|
| Version 7 has no newer MSI than 7.6 | From 7.7 on, there's only the MSIX package |
| Remote commands run in 5.1 | The default endpoint is Windows PowerShell. Use `-ConfigurationName PowerShell.7` |
| No events from version 7 | Its event log isn't [registered](../security/hardening/index.md#log-what-runs) |
| A saved password doesn't work on a new server | Only the same user on the same computer can read it |

## Not in the List?

- `Get-Error -Newest 1` shows the inner error, which is often the real one
- [PowerShell issues on GitHub](https://github.com/PowerShell/PowerShell/issues) lists bugs in version 7

## See also

- [Common issues](common-issues/index.md)
- [Diagnostics](diagnostics/index.md)
- [Authentication](../security/authentication/index.md)
