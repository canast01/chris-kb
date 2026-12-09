---
tags:
  - dell
  - security
description: "Dell VPLEX hardening checklist: accounts, password-policy, login banner, certificates, management network, call-home and patching, with commands from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — Hardening

<div class="kb-summary">
Hardening Dell VPLEX: separate accounts instead of shared admin and service logins, the password policy, a login banner, certificates, a restricted management network, and call-home, using commands from Dell's GeoSynchrony 6.2 SP2 CLI guide. Dell's VPLEX Security Configuration Guide has the full list.

*Applies to: VPLEX*
</div>

![Dell VPLEX — Hardening](../../../../../assets/storage-dell-vplex-security-hardening.svg)

## Before you begin

Commands come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). They
weren't run on a real system. Dell's **VPLEX Security Configuration Guide** is the full reference for hardening; this
page hasn't checked it. Plan every change and check the guide for your version.

## Hardening Checklist

| Area | What to do | How (from the CLI guide) |
|---|---|---|
| Accounts | One account per person; remove unused ones on **both** management servers in a Metro | `user list`, `user add`, `user remove` |
| Built-in accounts | Change the admin password at first use; keep admin and service passwords in a vault | `user passwd` |
| Password policy | Set minimum length, maximum age, expiry warning and reuse limits | `password-policy` |
| Directory accounts | Use LDAP or AD instead of local accounts where you can | `configuration configure-auth-service`, `authentication directory-service show` |
| Login banner | Show your organisation's warning text at login | `security set-login-banner -b <file>` |
| Certificates | Review and renew web and VPN certificates before they expire | `security list-certificates`, `security renew-all-certificates` |
| Sessions | Check who is logged in | `sessions` |
| Shell access | Only `service` has shell access; other users get restricted SCP (`/diag/share/in`, `/diag/share/out`) | Keep it that way; limit who knows the service password |
| Time | Keep clocks in sync, for logs and certificates | `configuration sync-time-show` |
| Call-home | Make sure Dell receives alerts | `notifications call-home test` |
| Software | Run a GeoSynchrony version Dell still supports, with current patches | `version -a`; Dell's release notes |

The `password-policy` command, according to the guide, can list the settings, set minimum length, minimum and maximum
password age, the expiry warning and the grace period, avoid reuse of the last 20 passwords, and reset the service
password.

## Network Segmentation

- Put the management server or MMCS ports on a restricted management network
- Allow SSH (port 22) and HTTPS for Unisphere only from administrator networks and jump hosts
- Keep the inter-cluster (WAN COM) links and the Cluster Witness network separate from user networks

## Validation Checks After Hardening

```text
VPlexcli:/> user list
VPlexcli:/> security list-certificates
VPlexcli:/> notifications call-home test
VPlexcli:/> health-check
```

- Only expected accounts exist on each management server
- Certificates aren't close to expiry
- A new SSH login shows the banner
- `health-check` shows no new errors

---

## See also

- [Vplex — Authentication](../authentication/)
- [Vplex — Access Control](../access-control/)
- [Vplex — Encryption](../encryption/)
