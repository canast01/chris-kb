---
tags:
  - deployment
  - security
search:
  boost: 1.5
description: "Plan and install CyberArk PAM Self-Hosted in the right order: Vault, PVWA, CPM and PSM, with server rules, key handling, sign-in and final tests."
---
# CyberArk PAM — Initial Deployment

<div class="kb-summary">
Plan and install CyberArk PAM Self-Hosted, in the right order.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: right
v: "1. Vault"
w: "2. PVWA\n(website)"
c: "3. CPM\n(changes passwords)"
p: "4. PSM\n(records sessions)"
t: "5. Test"
v -> w -> c -> p -> t
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

## Before you begin

- **Access:** administrator on the new servers, and physical access to the Vault server
- **Changes:** plan this with the vendor or a partner. A mistake with the Vault keys can lose every password
- **Names:** replace anything in `<angle_brackets>` with your own value

## The Parts

| Part | Job | Where |
|---|---|---|
| **Vault** | Stores all passwords | Its own server. **Not in a domain** |
| **DR Vault** | A copy that takes over | Its own server, at another site |
| **PVWA** | The website for people and scripts | A Windows server with IIS |
| **CPM** | Changes and checks passwords | Can share a server. Its own is better |
| **PSM** | Opens and records sessions | Can share a server. Its own is better |
| **PSM for SSH** | The same, for SSH | Its own Linux server |

There's no SQL Server to install. The Vault brings its own database.

## Before You Install

**Servers**

- Windows Server 2019 or 2022 for all parts. Newer versions work for some parts. Check the [system requirements](https://docs.cyberark.com/pam-self-hosted/latest/en/content/landing%20pages/lpsystemrequirements.htm)
- The vendor requires a **physical server** for a Vault in your own data center
- Install Windows from Microsoft's original media, and not from your company's image
- **Install nothing else on the Vault:** no antivirus, no backup agent, no monitoring agent

**Network**

| From | To | Port |
|---|---|---|
| PVWA, CPM, PSM | Vault and DR Vault | TCP 1858 |
| Users | PVWA | TCP 443 |
| CPM, PSM | The systems that you manage | Depends on the system |

More in [Ports](../architecture/ports.md).

**Keys**

You get two sets of files from the vendor. Look after them before you start:

| Set | Holds | Keep it |
|---|---|---|
| **Operator** | The server key. The Vault needs it to start | In a hardware security module (HSM), or away from the Vault's data |
| **Master** | The private recovery key. It opens **everything** | In a physical safe, with copies at two or more places. Two people are needed to get it |

Never copy the Master files to a server or a share.

## Install

The order matters. Each part needs the one before it.

1. **Vault.** The installer also locks down Windows. Then install the *PrivateArk Client* on it.
2. **PVWA.** Give IIS a certificate from your company's CA first.
3. **CPM.** It needs a working PVWA.
4. **PSM.** It needs Remote Desktop Services, and enough RDS licenses.
5. **PSM for SSH**, if you need it.
6. **DR Vault**, and the [backup](../operations/backup-restore/index.md).

After each part, run the vendor's hardening for it, and check that it's connected: **PVWA > System Health**.

Follow the [vendor's installation guide](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/installationoverview.htm) for the exact steps of your version.

## Set It Up

1. Change the password of the built-in `Administrator`. Put it in a physical safe, and don't use it for daily work.
2. Connect Active Directory with LDAPS, and require MFA. See [Authentication](../security/authentication/index.md).
3. Decide on the [Master Policy](../security/access-control/index.md#the-master-policy).
4. Create Safes, and give rights to groups. See [Access control](../security/access-control/index.md).
5. Send the logs to your SIEM. See [Hardening](../security/hardening/index.md#send-the-logs-away).

## Add the First Account

Use a **test account** on a test server.

1. Create a Safe for it, for example `TEST-Windows`.
2. Add the account: address, user name, password, and the right platform.
3. Click **Verify**. The CPM signs in with it.
4. Click **Change**. The password on the server is now a new one.
5. Click **Connect**. A session opens through the PSM.

Then add real accounts in small groups. **Before you add a service account, find out where its password is used.** If the CPM changes it, and a service still has the old one, that service stops.

## Verify

- **System Health** shows every part as connected
- A person from Active Directory can sign in with MFA, and sees only their own Safes
- Verify, Change and Connect work for the test account
- You can play the recording
- You restored one Safe from the backup
- You tested the [switch to the DR Vault](../operations/backup-restore/index.md#switch-to-the-dr-vault)

## See also

- [How it works](../architecture/how-it-works/index.md)
- [Procedures](../operations/procedures/index.md)
- [Hardening](../security/hardening/index.md)
