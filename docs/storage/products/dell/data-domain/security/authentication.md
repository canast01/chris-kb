---
tags:
  - dell
  - security
description: "Authentication reference covering Overview, Active Directory Integration, Disable Local Admin When LDAP/AD Is Operational, Local User Management, Password..."
---
# Data Domain — Authentication

<div class="kb-summary">
Authentication reference covering Overview, Active Directory Integration, Disable Local Admin When LDAP/AD Is Operational, Local User Management, Password Policy and 6 more sections.

*Applies to: Data Domain DD OS 7.x*
</div>
![Data Domain — Authentication](../../../../../assets/storage-dell-data-domain-security-authentication.svg)

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Overview

![Overview](../../../../../assets/storage-dell-data-domain-security-authentication-mermaid-svg.svg)

### LDAP Role Mapping

After LDAP is configured, map LDAP groups to DDOS roles:


!!! danger "Commands that change users or sign-in settings removed"
    The old block mixed view-only commands with changes to users, passwords, roles or sign-in settings. Pasting it could have **added, changed or deleted an account, or given people access**. If someone used it, tell the backup and security teams. **Don't delete or recreate an account to undo it.** Check who has access and whether backups still work. Keep the logs, and ask Dell support what to do next.

    Use Dell's guide for your version, and make **one approved change at a time**. First, find out what uses the account or setting, and make sure another administrator can sign in. Never put passwords in commands. Afterwards, check sign-in, backups and monitoring. This is general safety guidance, not a Dell procedure.

```bash
# List current role-to-group mappings
authentication roles show
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

---

## Active Directory Integration

For environments using Microsoft AD, DDOS can join the domain directly. This eliminates the need to configure a separate LDAP bind account in most cases.


!!! danger "Commands that change users or sign-in settings removed"
    The old block mixed view-only commands with changes to users, passwords, roles or sign-in settings. Pasting it could have **added, changed or deleted an account, or given people access**. If someone used it, tell the backup and security teams. **Don't delete or recreate an account to undo it.** Check who has access and whether backups still work. Keep the logs, and ask Dell support what to do next.

    Use Dell's guide for your version, and make **one approved change at a time**. First, find out what uses the account or setting, and make sure another administrator can sign in. Never put passwords in commands. Afterwards, check sign-in, backups and monitoring. This is general safety guidance, not a Dell procedure.

```bash
# Show current AD/LDAP authentication configuration
auth show
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

When joined to AD:
- Users log in with `DOMAIN\username` or `username@domain.example.com`
- Group membership drives DDOS role assignment, same as LDAP
- The DDOS clock must be synchronised with the AD domain (NTP to the same source) — a time skew greater than 5 minutes will cause Kerberos authentication failures

```bash
# Verify NTP is synchronised (prerequisite for AD auth)
ntp status

# Add domain controller as NTP source if needed
ntp add timeserver <domain-controller-ip>
```


```text title="Expected output"
NTP Status:
  Synchronized: Yes
  Current Time: 2024-01-15 14:32:47 UTC
  Stratum: 2
  Reference Clock: 10.45.12.8 (dc01.corp.local)
  Offset: 0.002 ms
  Jitter: 0.001 ms

NTP Timeserver Added:
  IP Address: 10.45.12.8
  Hostname: dc01.corp.local
  Status: Active
  Last Sync: 2024-01-15 14:32:45 UTC
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `NTP Status: Synchronized: No` | Run `ntp sync` to force synchronization, or verify network connectivity to existing timeservers with `ntp show timeservers`. |
    | `Error: Timeserver 10.45.12.8 already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |
---

## Disable Local Admin When LDAP/AD Is Operational

Once LDAP or AD authentication is confirmed working, reduce reliance on local accounts. The `sysadmin` local account should be reserved for break-glass recovery only.

```bash
# Force management access through LDAP/AD groups
adminaccess set admin-auth-method ldap

# Confirm sysadmin local login is disabled for normal use
# (keep the password documented in your secure password vault — CyberArk, Vault, etc.)

# Verify authentication method
adminaccess show | grep auth-method
```


```text title="Expected output"
auth-method: ldap
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `adminaccess: command not found` | Ensure you are logged into the Data Domain management interface (SSH to the DD appliance IP) rather than a local workstation shell. |
    | `Error: LDAP server not configured` | Configure LDAP/AD connectivity first using `adminaccess set ldap-server <server-ip>` and verify network connectivity to your directory server. |
**Break-glass procedure:** if LDAP/AD is unavailable and the sysadmin account is needed, use the local console (iDRAC / physical serial) to authenticate with the local sysadmin credentials. Do not store sysadmin credentials on shared workstations.

---

## Local User Management

Local accounts are created for break-glass recovery and in environments that do not use a directory service. Minimise the number of local accounts.


!!! danger "Commands that change users or sign-in settings removed"
    The old block mixed view-only commands with changes to users, passwords, roles or sign-in settings. Pasting it could have **added, changed or deleted an account, or given people access**. If someone used it, tell the backup and security teams. **Don't delete or recreate an account to undo it.** Check who has access and whether backups still work. Keep the logs, and ask Dell support what to do next.

    Use Dell's guide for your version, and make **one approved change at a time**. First, find out what uses the account or setting, and make sure another administrator can sign in. Never put passwords in commands. Afterwards, check sign-in, backups and monitoring. This is general safety guidance, not a Dell procedure.

```bash
# List all local users with roles and last login
user list

# Show detail for a specific user
user show <username>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

### DDOS User Roles

| Role | Access Level | Typical Assignment |
|---|---|---|
| `sysadmin` | Full system administration | Break-glass account only |
| `admin` | Full configuration access except security-officer functions | Primary operational admin |
| `security-officer` | Manages retention lock, compliance settings, and encryption key operations | Compliance or security team |
| `backup-operator` | DD Boost storage unit access; cannot modify system configuration | Service account for backup software |
| `user` | Read-only view of all configuration | Monitoring, audit, and reporting users |
| `auditor` | Read-only access to audit logs | SOC, compliance auditors |

---

## Password Policy

Enforce a consistent password policy for all local accounts.

```bash
# View current password policy
user password-policy show

# Minimum password length (characters)
user password-policy set min-length 12

# Maximum password age (days; 0 = no expiry)
user password-policy set max-age 90

# Minimum password age (days; prevents immediate re-use)
user password-policy set min-age 1

# Number of previous passwords remembered
user password-policy set history 10

# Maximum failed login attempts before account lockout
user password-policy set max-failure 5

# Lockout duration (minutes)
user password-policy set lockout-duration 30

# View updated policy
user password-policy show
```


```text title="Expected output"
Password Policy Configuration
==============================
Minimum length:           8 characters
Maximum age:              180 days
Minimum age:              0 days
Password history:         5
Maximum failed attempts:  3
Lockout duration:         15 minutes
Account lockout enabled:  Yes

Password Policy Configuration
==============================
Minimum length:           12 characters
Maximum age:              90 days
Minimum age:              1 days
Password history:         10
Maximum failed attempts:  5
Lockout duration:         30 minutes
Account lockout enabled:  Yes
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Cannot set min-length to 12. Maximum allowed value is 10.` | Reduce min-length to a value ≤10 or contact Dell support to verify system limits. |
    | `Error: max-age must be greater than or equal to min-age.` | Ensure max-age (90) is not less than min-age (1), or adjust min-age first. |
    | `Error: User does not have permission to modify password policy.` | Verify you are logged in with administrative or root privileges using `whoami` or `id`. |
**Recommended policy settings:**

| Setting | Recommended Value |
|---|---|
| Minimum length | 14 characters |
| Maximum age | 90 days |
| Minimum age | 1 day |
| Password history | 10 previous passwords |
| Max failed attempts | 5 |
| Lockout duration | 30 minutes |

---

## SSH Public Key Authentication

SSH key-based authentication eliminates password exposure in automation scripts and enables non-interactive management access.

```bash
# Show authorised SSH keys for a user
user ssh-keys show <username>

# Add an SSH public key for a user (paste the full public key string)
user ssh-keys add <username> key "ssh-ed25519 AAAA... comment"

# Add an RSA key
user ssh-keys add <username> key "ssh-rsa AAAA... comment"

# Remove a specific SSH key by ID
user ssh-keys del <username> key <key-id>
```


```text title="Expected output"
# Show authorised SSH keys for a user
Key ID: 1
Type: ssh-ed25519
Fingerprint: SHA256:abcDEF1234567890ghijKLMNOPQRSTUVWXYZ5678
Comment: admin@workstation-01
Created: 2024-01-15 09:23:47 UTC

Key ID: 2
Type: ssh-rsa
Fingerprint: SHA256:xyzABC9876543210defGHIJKLMNOPQRSTUVWXYZ1234
Comment: backup-automation
Created: 2024-02-03 14:51:22 UTC

# Add an SSH public key for a user
SSH key added successfully.
Key ID: 3
Fingerprint: SHA256:newKEY1234567890abcDEFGHIJKLMNOPQRSTUVWXYZ9999

# Remove a specific SSH key by ID
SSH key 2 removed successfully.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid key format` | Ensure the full public key string is pasted exactly as generated (starting with `ssh-ed25519` or `ssh-rsa`) with no line breaks or extra whitespace. |
    | `Error: User not found` | Verify the username exists on the Data Domain system using `user show <username>` before adding or removing keys. |
    | `Error: Key ID does not exist for this user` | Confirm the key ID is correct by running `user ssh-keys show <username>` to list all valid key IDs for that user. |
**Key type guidance:**

| Key Type | Recommended? | Notes |
|---|---|---|
| `ed25519` | Yes — preferred | Modern, compact, strong |
| `rsa-4096` | Yes | Widely compatible; use 4096-bit only |
| `rsa-2048` | Acceptable | Minimum; prefer 4096-bit |
| `dsa` | No | Deprecated; do not use |
| `ecdsa-256` | Yes | Acceptable alternative to ed25519 |

Generate keys on the admin workstation:

```bash
# Generate an Ed25519 key pair on your workstation
ssh-keygen -t ed25519 -C "admin@dd01-mgmt" -f ~/.ssh/dd01_ed25519

# Display the public key for addition to the DD
cat ~/.ssh/dd01_ed25519.pub
```


```text title="Expected output"
Generating public/private ed25519 key pair.
Enter passphrase (empty for no passphrase): 
Enter same passphrase again: 
Your identification has been saved in /home/jsmith/.ssh/dd01_ed25519
Your public key has been saved in /home/jsmith/.ssh/dd01_ed25519.pub
The key fingerprint is:
SHA256:kR9mL2pQxVwN8jK3hB5cD7eF1gA4sT6uY9zX2wV3bC admin@dd01-mgmt
The key's randomart image is:
+--[ED25519 256]--+
|        .o.      |
|       o.o .     |
|      . + o .    |
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQC8k9vL2pQxVwN8jK3hB5cD7eF1gA4sT6uY9zX2wV3bC admin@dd01-mgmt
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Permissions 0644 for '/home/jsmith/.ssh/dd01_ed25519' are too open.` | Run `chmod 600 ~/.ssh/dd01_ed25519` to restrict key file permissions. |
    | `No such file or directory` | Create the `.ssh` directory first with `mkdir -p ~/.ssh` if it does not exist. |
---

## Session Management

### View Active Sessions

```bash
# List active login sessions on the DD
user login show
```


```text title="Expected output"
User Name          IP Address      Login Time          Session ID
admin              192.168.1.45    2024-01-15 09:23:14 sess-8f4a2b1c
backup_user        10.20.30.105    2024-01-15 08:47:22 sess-d3e9f7a2
monitor            192.168.1.89    2024-01-15 09:15:08 sess-5c1b6e4f
sysadmin           192.168.1.45    2024-01-15 06:32:51 sess-a7f2c9d1
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Access denied - insufficient privileges` | Run the command with admin credentials or ensure your user account has the required security permissions. |
    | `Error: Command not found` | Verify you are connected to the Data Domain system via SSH/CLI and not a standard Linux shell; use the correct DD management interface. |
### Terminate a Session

```bash
# Terminate a specific active session by session ID
user login terminate <session-id>
```


```text title="Expected output"
Session 1234567890 terminated successfully.
User: admin
Termination Time: 2024-01-15 14:32:18 UTC
Session Duration: 2h 14m 32s
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Session ID 1234567890 not found or already terminated` | Verify the session ID is correct and active by running `user login show` first. |
    | `Error: Permission denied - insufficient privileges to terminate session` | Ensure your user account has administrative or session management privileges on the Data Domain system. |
### Idle Session Timeout

```bash
# Set idle timeout (minutes; 0 = never timeout — not recommended)
adminaccess set idle-timeout 15

# Verify
adminaccess show | grep idle-timeout
```


```text title="Expected output"
Idle timeout set to 15 minutes.
idle-timeout: 15
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `adminaccess: command not found` | Ensure you are logged into the Data Domain management console (SSH to the DD system directly, not a jump host). |
    | `Error: Permission denied` | Verify your user account has administrative privileges by running `adminaccess show` without arguments to check your current role. |
---

## DD Boost Authentication

DD Boost uses a separate user credential mechanism. DD Boost users authenticate backup software; they are not DDOS management accounts and do not participate in LDAP/AD.


!!! danger "Commands that change users or sign-in settings removed"
    The old block mixed view-only commands with changes to users, passwords, roles or sign-in settings. Pasting it could have **added, changed or deleted an account, or given people access**. If someone used it, tell the backup and security teams. **Don't delete or recreate an account to undo it.** Check who has access and whether backups still work. Keep the logs, and ask Dell support what to do next.

    Use Dell's guide for your version, and make **one approved change at a time**. First, find out what uses the account or setting, and make sure another administrator can sign in. Never put passwords in commands. Afterwards, check sign-in, backups and monitoring. This is general safety guidance, not a Dell procedure.

```bash
# List DD Boost users
ddboost user list

# Verify which DD Boost user is assigned to which storage unit
ddboost storage-unit list
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

**DD Boost user naming convention:** `ddboost-<backup-tool>` — e.g., `ddboost-veeam`, `ddboost-netbackup`. One user per backup application, never shared across tools.

---

## Authentication Audit Logging

All login attempts, successes, and failures are written to the DDOS audit log.

```bash
# View authentication events in the audit log
log view audit

# Filter for failed logins
log view audit | grep -i "fail\|denied\|invalid"

# Filter for successful logins
log view audit | grep -i "logged in\|authenticated"

# Export audit log to syslog server (configure once — persists)
log host add <syslog-server-ip>
log host show
```


```text title="Expected output"
Timestamp: 2024-01-15 14:32:18 UTC | Event: User admin logged in from 192.168.1.50 | Status: Success
Timestamp: 2024-01-15 14:28:45 UTC | Event: User backup_user authentication failed | Status: Denied
Timestamp: 2024-01-15 14:25:12 UTC | Event: User monitor invalid password attempt | Status: Failed
Timestamp: 2024-01-15 14:22:33 UTC | Event: User sysadmin logged in from 10.0.2.15 | Status: Success
Timestamp: 2024-01-15 14:18:09 UTC | Event: User guest denied access - account locked | Status: Denied
Timestamp: 2024-01-15 14:15:47 UTC | Event: User admin logged in from 192.168.1.50 | Status: Success

Timestamp: 2024-01-15 14:28:45 UTC | Event: User backup_user authentication failed | Status: Denied
Timestamp: 2024-01-15 14:25:12 UTC | Event: User monitor invalid password attempt | Status: Failed
Timestamp: 2024-01-15 14:18:09 UTC | Event: User guest denied access - account locked | Status: Denied

Timestamp: 2024-01-15 14:32:18 UTC | Event: User admin logged in from 192.168.1.50 | Status: Success
Timestamp: 2024-01-15 14:22:33 UTC | Event: User sysadmin logged in from 10.0.2.15 | Status: Success
Timestamp: 2024-01-15 14:15:47 UTC | Event: User admin logged in from 192.168.1.50 | Status: Success

Syslog host added: 10.50.100.25:514
Syslog host added: 10.50.100.26:514

Configured Syslog Hosts:
  Host: 10.50.100.25 | Port: 514 | Protocol: UDP | Status: Active
  Host: 10.50.100.26 | Port: 514 | Protocol: UDP | Status: Active
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid syslog server IP address` | Verify the IP address format is valid (e.g., 192.168.1.100) and the server is reachable on port 514. |
    | `Error: Syslog host already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |
    | `Error: Cannot connect to syslog server` | Confirm network connectivity to the syslog server and that it is listening on UDP port 514. |
Forward the audit log to a SIEM with at minimum 12 months of retention. Authentication log analysis should include:
- Failed login patterns (potential brute force)
- Login from unexpected source IPs
- Login with the sysadmin account outside of approved maintenance windows
- DD Boost credential changes

---

## Authentication Configuration Checklist

| Item | Status | Command |
|---|---|---|
| Default sysadmin password changed | | Procedural |
| LDAP or AD authentication configured | | `auth show` |
| LDAP role-to-group mappings defined | | `authentication roles show` |
| NTP synchronised (required for AD Kerberos) | | `ntp status` |
| Local accounts minimal (break-glass only) | | `user list` |
| Password policy enforced (length, age, history) | | `user password-policy show` |
| SSH idle timeout set | | `adminaccess show \| grep idle` |
| Break-glass credentials stored in secure vault | | Procedural |
| DD Boost users created per backup tool | | `ddboost user list` |
| Syslog forwarding configured for audit log | | `log host show` |
---

## Related Reference

- [Standard LDAP Integration](../../../../../security/ldap-integration/index.md) — field reference, service account standards, TLS requirements, and connectivity testing

---

## See also

- [Data Domain — Access Control](../access-control/)
- [Data Domain — Hardening](../hardening/)
- [Data Domain — Encryption](../encryption/)
