---
tags:
  - security
description: "How the CyberArk Vault encrypts passwords, where to keep the server, Operator and Master keys, and how to use TLS for PVWA, LDAP, PSM and syslog."
---
# CyberArk — Encryption

<div class="kb-summary">
How the Vault encrypts data, and how to look after its keys.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: right
p: "Password"
k: "Its own key\n(AES-256)"
s: "Server key\n(Operator)"
m: "Recovery key\n(Master)"
p -> k: "encrypted with"
k -> s: "opened by"
k -> m: "in an emergency"
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

## Before you begin

- **Access:** two people, for everything that has to do with the Master key
- **Changes:** never change a key or an algorithm on a running Vault without vendor support
- **Names:** replace anything in `<angle_brackets>` with your own value

## How the Data Is Protected

- Each version of each password or file has **its own key** (AES-256)
- The data is only decrypted for a user who has the right to it. It's also encrypted in the backup, and on the way to the user
- Recordings are files in a Safe, so they have the same protection
- The settings are in `DBParm.ini`. The defaults are `AES-256` and `RSA-4096`. **Leave them**

## The Keys

| Key | For | Keep it |
|---|---|---|
| **Server key** (Operator) | Starts the Vault | In an HSM. If not, on media that's only connected for the start |
| **Public recovery key** (Operator) | Lets the Master open Safes in an emergency | With the server key |
| **Private recovery key** (Master) | Opens **everything**, together with the Master password | **In a physical safe, never on a server** |

- **Never keep the keys together with the backup.** Someone with both can read everything
- Have copies at two or more places. If all copies of the Operator keys are lost, the Vault can't start again
- Keep the Master key and the Master password apart, so that two people are needed
- Check once a year that the media can still be read

If the server key is on the Vault's own disk, the Vault can start by itself. That's easier, but someone with a copy of the disk has the key too. **An HSM solves both.** It needs a plan with the vendor.

## If a Key Was Lost or Copied

1. Tell your security team, and call vendor support.
2. **Don't restart the Vault** if the server key is missing. While it's running, you still have your passwords.
3. If someone may have the Master key: treat **all** passwords in the Vault as known. Ask support for new keys, then change the passwords.

## On the Network

| From | To | Use |
|---|---|---|
| Browser, scripts | PVWA | HTTPS with a certificate from your CA. TLS 1.2 or 1.3 |
| PVWA, CPM, PSM | Vault, port 1858 | The vendor's own encrypted protocol. From 14.0, TLS is possible too |
| Vault | Active Directory | **LDAPS.** The default isn't encrypted |
| Vault | SIEM | Syslog with **TLS.** The default is UDP, without encryption |
| User | PSM | RDP with TLS, and a certificate that the users trust |
| CPM | Your systems | SSH or HTTPS, and never Telnet |

## Certificates

Write down when each one ends, and replace it a month before:

- PVWA website, on all servers and the load balancer
- PSM, for RDP
- Your CA certificate on the Vault, for LDAPS and syslog
- The certificate of your identity provider, for SAML

```powershell
Get-ChildItem Cert:\LocalMachine\My | Select-Object Subject, NotAfter, Thumbprint | Sort-Object NotAfter
```

## Verify

- `recprv.key` isn't on any server, share or backup
- Two people can get the keys, and they can be read
- The browser shows no certificate warning, on every PVWA
- LDAP uses port 636, and syslog uses TLS

## See also

- [Backup & Restore](../../operations/backup-restore/index.md)
- [Vendor: server keys](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/server-keys.htm)
- [Vendor: DBParm.ini](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasref/dbparm.ini.htm)
