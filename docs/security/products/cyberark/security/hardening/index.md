---
tags:
  - security
description: "Protect the CyberArk servers: isolate the Vault, harden PVWA, CPM and PSM, patch safely, send logs to a SIEM and know which alerts matter most."
---
# CyberArk — Hardening

<div class="kb-summary">
Protect the servers that hold all your passwords.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: right
a: "Vault alone:\nno domain, no agents"
b: "Few admins,\nall with MFA"
c: "Harden PVWA,\nCPM, PSM"
d: "Logs to SIEM"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

## Before you begin

- **Access:** administrator of the servers
- **Changes:** run the hardening in a test environment first. It turns off Windows features, and can break other programs on the server
- **Names:** replace anything in `<angle_brackets>` with your own value

Someone who controls these servers has all your passwords. Protect them like your domain controllers.

## The Vault

The vendor's rules:

- [ ] It's **not in a domain**
- [ ] Nothing else is installed: no antivirus, no agent, no remote control tool
- [ ] Only TCP 1858 is open. The Vault manages the Windows firewall by itself. **Don't change it by hand**
- [ ] It uses **no DNS**. Attackers can use DNS to get data out
- [ ] It's a physical server, if it's in your own data center. If it's virtual anyway, the VMware and storage admins can copy it. Then protect these like the Vault
- [ ] The local administrator has its own password, which is used nowhere else
- [ ] The remote console of the hardware (iDRAC, iLO) is on a separate network, with its own password
- [ ] The DR Vault has the **same** protection

**If your company needs antivirus on every server,** get a written exception. Don't install it "only for a scan".

## PVWA, CPM and PSM

- [ ] Run the vendor's hardening for each one, and **again after each upgrade**
- [ ] Nothing else is installed on them
- [ ] Only a few accounts can sign in, and they can't sign in to normal servers or PCs
- [ ] Your admins go through the PSM to reach them
- [ ] The PVWA isn't open to the internet
- [ ] On the PSM, *AppLocker* allows only the programs that you need
- [ ] On the PSM, the print spooler and other services that you don't need are off

If the servers are in a domain, a domain administrator can take them over. The vendor says that you should think about keeping them out of it. If they must be in it, put them in their own OU, with their own rules.

## Windows Updates

1. Install them every month, in the test environment first.
2. The Vault has no internet. The vendor describes a [dedicated WSUS server](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/integratedvwithwindowspatchserver.htm) with HTTPS. The connection is only open during the update.
3. Update the DR Vault first, and check that it works.
4. Then update the main Vault, and the others one after another.

Before you restart a Vault, be sure that the [server key](../encryption/index.md#the-keys) is there, and that the DR Vault doesn't take over by itself.

## Send the Logs Away

In `DBParm.ini` on the Vault **and the DR Vault**:

```ini
SyslogServerIP=<siem_address>
SyslogServerPort=<tls_port>
SyslogServerProtocol=TLS
SyslogTrustedCAPath=<path_to_ca_certificate.pem>
SyslogTranslatorFile=Syslog\<your_format>.xsl
```

Then restart the Vault, at a planned time. Without `SyslogServerProtocol`, it uses UDP, which isn't encrypted. The [vendor's page](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/integrating-with-siem-applications.htm) has all settings.

## Alerts That Matter

| Event | Why |
|---|---|
| `Master` or `Administrator` signs in | It should almost never happen |
| Someone signs in to Windows on the Vault | The same |
| Many failed sign-ins | Someone may be guessing |
| Someone gets rights on a Safe, or joins *Vault Admins* | It could be an attacker who gives themselves access |
| Someone gets many passwords in a short time | Data theft, or a broken script |
| The Master Policy or a platform changes | It could turn off recording |
| **No more logs arrive** | A problem, or someone turned them off |

Test each alert once.

## Verify

- From a normal PC, you can't reach the Vault: neither port 1858 nor remote desktop
- From the PVWA, port 1858 works:

    ```powershell
    Test-NetConnection -ComputerName <vault> -Port 1858
    ```

- A test sign-in arrives in the SIEM, and raises an alert
- After hardening: sign in, Verify, Change, Connect and recording still work

## See also

- [Access control](../access-control/index.md)
- [Vendor: security fundamentals](https://docs.cyberark.com/pam-self-hosted/latest/en/content/security/security%20fundamentals-introduction.htm)
- [Vendor: rules for the Vault server](https://docs.cyberark.com/pam-self-hosted/latest/en/content/security/cyberark-dv-server-security-standards-requirements.htm)
