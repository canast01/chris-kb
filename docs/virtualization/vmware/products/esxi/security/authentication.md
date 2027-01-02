---
tags:
  - esxi
  - security
  - vmware
  - vsphere-8
description: "How people sign in to ESXi: local accounts, password rules and Active Directory, and how to make it safer."
---
# ESXi — Authentication

<div class="kb-summary">
How people sign in to ESXi: local accounts, password rules and Active Directory, and how to make it safer.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

ESXi Authentication Paths

## Authentication Flow

```plantuml
@startuml
skinparam sequenceMessageAlign center

participant "Admin" as Admin
participant "vCenter\n(via vSphere Client)" as VC
participant "ESXi Host" as ESXi
participant "AD Domain\nController" as AD

note over Admin,AD: Path 1 — Login via vCenter (recommended)
Admin -> VC: Login (DOMAIN\\user)
VC -> AD: Validate via SSO identity source
AD --> VC: Auth OK + group membership
VC -> ESXi: Propagate session token
ESXi --> Admin: Access granted per role

note over Admin,AD: Path 2 — Direct ESXi login (LDAP/AD joined host)
Admin -> ESXi: SSH or DCUI (DOMAIN\\user)
ESXi -> AD: Kerberos / LDAP bind (svc-esxi account)
AD --> ESXi: Auth result + ESX Admins group check
ESXi --> Admin: Shell session opened
@enduml
```

## Local Account Management

### Check Local Accounts


!!! danger "Command that deleted a local account removed"
    The old block listed accounts, then **deleted one**. Its sample list included **`vpxuser`, which vCenter uses to manage the host**, as well as other accounts the system may need. **An account you don't recognise may still be needed.** If anyone used the command, check the host's connection in vCenter and what used the account. Make sure another approved administrator can sign in. **Don't recreate accounts, reset passwords, reconnect the host or restart it.** Keep the logs, and contact VMware support. This is general safety guidance, not a vendor procedure.

```bash
# Show all local accounts
esxcli system account list
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

---

## Before you begin

- **Access:** the *Administrator* role on the host
- **Way back:** save the current settings first, and keep a second way to sign in. Security settings can lock you out
- **Test:** try it on one test system first, and get approval for the real one

---

## Password Policy

Apply the following via host profile or ESXCLI on each host.

| Parameter | Recommended Value | ESXCLI Path |
|---|---|---|
| Minimum password length | 12 characters | `Security.PasswordQualityControl` |
| Complexity | Upper, lower, digit, and special | `Security.PasswordQualityControl` |
| Password history | Last 5 passwords | `Security.PasswordHistory` |
| Failed login lockout threshold | 5 attempts | `Security.AccountLockFailures` |
| Lockout duration | 15 minutes | `Security.AccountUnlockTime` |
| Root password expiry | 365 days (or manage manually) | Managed via `chage` in ESXi Shell |

Configure via advanced settings:

```bash
# View current password quality settings
esxcli system settings advanced list -o /Security/PasswordQualityControl

# Set password complexity requirements
esxcli system settings advanced set \
  -o /Security/PasswordQualityControl \
  -s "similar=deny retry=3 min=disabled,disabled,disabled,7,7"

# Failed login lockout
esxcli system settings advanced set -o /Security/AccountLockFailures -i 5
esxcli system settings advanced set -o /Security/AccountUnlockTime -i 900
```


```text title="Expected output"
The set commands return no output on success. The list output shows the option's
current and default values; exact fields vary by host and release. See
https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_system.html
```

Or via Host Profile: **Policies and Profiles → Host Profile → Security → Security Settings → Login Banner / Password Policy**

---

## Active Directory Integration

### Join ESXi Host to Active Directory Domain

> **Note**: Joining ESXi directly to AD is supported but not the recommended pattern for most environments. The preferred approach is to use vCenter as the AD identity broker and maintain lockdown mode on hosts. Only join ESXi hosts to AD if there is a specific operational requirement.

There is no ESXCLI command for joining a domain. Join the host from the vSphere Client (or Host Profiles / vSphere Authentication Proxy); see the vSphere Security guide: https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security-8-0.html

Via vSphere Client: **Host → Configure → System → Authentication Services → Change**

After joining, AD users can be assigned roles in vCenter on this host. Before 8.0 U3, the AD group `ESX Admins` gets administrator access by itself. See below.

### ESX Admins Group (Security Note)

Before 8.0 U3, every member of an AD group called `ESX Admins` is administrator on each joined host.

!!! danger "It's also a risk if the group doesn't exist"
    Anyone who may create groups in AD can then **make** this group, join it, and control all hosts. Attackers did this (CVE-2024-37085). Deleting or renaming the group doesn't help.

**What to do:** update to 8.0 U3 or newer. For 7.0 there's no patch. Until then, change these three settings on each host, as in [KB 369707](https://knowledge.broadcom.com/external/article/369707):

| Advanced setting | Change it to |
|---|---|
| `Config.HostAgent.plugins.hostsvc.esxAdminsGroupAutoAdd` | `false` |
| `Config.HostAgent.plugins.hostsvc.esxAdminsGroup` | empty |
| `Config.HostAgent.plugins.vimsvc.authValidateInterval` | `90` |

Host → Configure → System → **Advanced System Settings → Edit**. Do your own admins use this group? Then give another group a role first.

---

## Authentication Hardening

### Disable PAM Telnet and FTP (If Enabled)

```bash
# Check if telnet or FTP is enabled
esxcli network firewall ruleset list | grep -E "telnet|ftp"

# Disable them
esxcli network firewall ruleset set --enabled false --ruleset-id ftpClient
esxcli network firewall ruleset set --enabled false --ruleset-id ftpServer
```

### SSH Key-Based Authentication

For break-glass SSH access, prefer key-based authentication over passwords:

```bash
# On the ESXi host — create authorized_keys directory
mkdir -p /etc/ssh/keys-root
# Add the public key
chmod 600 /etc/ssh/keys-root/authorized_keys
chown root:root /etc/ssh/keys-root/authorized_keys

# Verify key is loaded
ssh -i ~/.ssh/id_rsa root@<esxi-host> "esxcli system version get"
```

Keys are not persisted across reboots on stateless ESXi (Auto Deploy) without configuration in the host profile.

### SSH Hardening (ESXi SSHD)

If SSH must remain enabled temporarily, review `/etc/ssh/sshd_config`:

```bash
# View current SSH config
cat /etc/ssh/sshd_config | grep -v "^#" | grep -v "^$"

# Key hardening settings to verify:
# PermitRootLogin yes          (required for break-glass on ESXi)
# PasswordAuthentication yes   (ESXi default; disable if using key-only)
# ClientAliveInterval 300      (disconnect idle sessions after 5 minutes)
# ClientAliveCountMax 0        (strict: no keepalive retries before disconnect)
# AllowTcpForwarding no        (disable port forwarding)
# X11Forwarding no             (disable X11)
```

Note: `/etc/ssh/sshd_config` changes do not persist across reboots unless stored in a persistent config location or enforced via host profile.

---

## Login Banner

Display a legal / unauthorised access warning banner on SSH and DCUI logins:

```bash
# Set login banner
esxcli system settings advanced set \
  -o /Config/Etc/issue \
  -s "AUTHORISED USERS ONLY. This system is monitored. Unauthorised access is prohibited."

# Verify
esxcli system settings advanced list -o /Config/Etc/issue
```


```text title="Expected output"
The set command returns no output on success. The list output shows the option's
current string value; exact fields vary by host and release. See
https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_system.html
```

The banner appears on SSH login and in the DCUI. Configure via Host Profile to enforce consistently.

---

## Authentication Audit

### Events to Monitor

Forward `/var/log/auth.log` and `/var/log/shell.log` to SIEM. Alert on:

| Event | Alert Priority |
|---|---|
| Multiple failed SSH logins (>3 in 1 minute) | High — brute force attempt |
| Successful root SSH login | Medium — unusual; should be near zero |
| Shell commands executed as root | High — log all commands |
| Account locked out (PAM lockout) | Medium |
| Local account added | High — unexpected account creation |

```bash
# View recent authentication failures
grep "Failed\|Invalid\|Authentication failure" /var/log/auth.log | tail -20

# View shell commands
grep -v "^#" /var/log/shell.log | tail -50

# View DCUI logins
grep "dcui\|DCUI\|login" /var/log/vobd.log | tail -20
```


```text title="Expected output"
Output varies by host (log contents). See the ESXi log file locations in the vSphere
Monitoring and Performance / vSphere Security documentation:
https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security-8-0.html
```

### Verify Logs Are Forwarding

```bash
# Confirm syslog configuration
esxcli system syslog config get

# Confirm log forwarding is working (check SIEM for recent ESXi entries)
# Or generate a test entry
logger -t esxi-auth-test "Test auth log entry $(date)"
```

---

## Related Reference

- [Standard LDAP Integration](../../../../../security/ldap-integration/index.md) — field reference, service account standards, TLS requirements, and connectivity testing
- [Standard SAML Configuration](../../../../../security/saml-configuration/index.md) — SP/IdP setup, Azure AD and Okta steps, attribute mapping, and security requirements

## See also

- [ESXi Access Control](../access-control/)
- [ESXi — Hardening](../hardening/)
