---
tags:
  - dell
  - security
description: "Authentication for VPLEX management is split across two interfaces: SSH-based vplexcli access (local VMS accounts only) and the Unisphere for VPLEX web..."
---
# Dell VPLEX — Authentication

<div class="kb-summary">
Authentication for VPLEX management is split across two interfaces: SSH-based `vplexcli` access (local VMS accounts only) and the Unisphere for VPLEX web GUI (local accounts or LDAP/AD-integrated accounts).

*Applies to: VPLEX*
</div>
![Dell VPLEX — Authentication](../../../../../assets/storage-dell-vplex-security-authentication.svg)

![Dell VPLEX — Authentication](../../../../../assets/storage-dell-vplex-security-authentication-mermaid-svg.svg)

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Local Accounts

VPLEX management access is provided through local accounts on the VPLEX Management Server (VMS).

| Account | Purpose | Access Method |
|---|---|---|
| `service` | Primary CLI management account; used for `vplexcli` access | SSH to VMS, then `vplexcli` |
| `admin` | VMS OS-level administrative access | SSH to VMS OS shell; restrict to break-glass use |
| Custom automation accounts | Named accounts for scripts and monitoring | SSH key authentication; no interactive login |

### Password Policy

- Change all default passwords immediately after initial VPLEX deployment.
- Enforce minimum password length of 16 characters for VMS local accounts.
- Rotate the `service` account password after any personnel change for staff with access.
- Store credentials in a privileged access management (PAM) system or secrets manager — not in plain-text runbooks.
- Do not share the `service` account interactively; use named accounts for individual operators where possible.

### SSH Key Authentication

Configure SSH key authentication for the `service` account and any automation accounts:

```bash
# On the operator/automation host: generate an SSH key pair (if not already done)
ssh-keygen -t ed25519 -C "vplex-automation@example.com" -f ~/.ssh/vplex_ed25519

# Copy the public key to the VMS (first-time setup requires password authentication)
ssh-copy-id -i ~/.ssh/vplex_ed25519.pub service@<VMS_IP>

# Verify key-based login works
ssh -i ~/.ssh/vplex_ed25519 service@<VMS_IP> "vplexcli -q -e 'health-check'"
```


```text title="Expected output"
Generating public/private ed25519 key pair.
Enter passphrase (empty for no passphrase): 
Enter same passphrase again: 
Your identification has been saved in /home/automation/.ssh/vplex_ed25519
Your public key has been saved in /home/automation/.ssh/vplex_ed25519.pub
The key fingerprint is:
SHA256:kR9mL2pQxZ7vN4jH8sT1wY3aB5cD6eF9gH0iJ2kL3mN vplex-automation@example.com
The key's randomart image is:
+--[ED25519 256]--+
|        .o+o.    |
|       o.o.o .   |
|      . + o . .  |
+----[SHA256]-----+
/home/automation/.ssh/vplex_ed25519.pub)
Number of key(s) added: 1

Now try logging in with:	"ssh -i '/home/automation/.ssh/vplex_ed25519' 'service@192.168.50.42'"

CLUSTER_STATUS: HEALTHY
COMPONENT_STATUS: OK
LAST_CHECK: 2024-01-15T09:47:33Z
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Permission denied (publickey,password).` | Verify the public key was copied to `~service/.ssh/authorized_keys` on the VMS and check that SSH permissions are 600 on the key file and 700 on the .ssh directory. |
    | `ssh-copy-id: INFO: Source of key(s) to be installed: "/home/automation/.ssh/vplex_ed25519.pub" ... Permission denied (password).` | Ensure the service account password is correct and SSH password authentication is enabled on the VMS (check `PasswordAuthentication yes` in `/etc/ssh/sshd_config`). |
    | `vplexcli: command not found` | Confirm the vplexcli binary is installed and in the PATH on the VMS, or use the full path to the executable. |
After SSH key authentication is confirmed to work for all operators and automation accounts, disable password-based SSH authentication on the VMS:


!!! danger "SSH settings and restart steps removed"
    The old block turned off password sign-ins and restarted SSH. The page said to test keys first, **but didn't check the settings before the restart**. **If someone used it, keep every working session open, even if sign-ins still work.** Contact the storage and security teams, and check approved console access. From a **separate** session, test an allowed account, emergency access and important services. **Don't restart SSH or the system, turn off the firewall, or keep changing settings.** Keep the logs. If people or services have lost access, treat it as an outage. **Contact vendor support before changing anything else.** This is general safety guidance. It wasn't checked against a vendor guide.

**Use the vendor's current guide for your exact version.** Standard Linux changes may be unsupported, replaced by an update, or stop the product from working.

1. Get the product owner and vendor support to confirm which sign-in settings you can change.
2. List every account and system that connects, including management, backup, monitoring, cluster and support access.
3. Back up the settings and test the recovery plan. Keep a session open and check approved console access.
4. Test allowed keys or accounts from a **separate** session. Make sure blocked accounts can't sign in.
5. Get approval and follow the vendor's plan for **one system at a time**. Check all services and connections before changing another.
6. If anything fails, stop and contact support. **Don't rebuild keys, create accounts, restart services or weaken security to clear an error.**

**Before and after any approved change, test every allowed account from a separate session.** Keep an existing session open the whole time.

## LDAP / Active Directory Integration

VPLEX supports LDAP and Active Directory integration for authentication to the Unisphere for VPLEX web GUI. `vplexcli` via SSH always uses local VMS accounts regardless of LDAP configuration.

### Supported Configurations

| Configuration | Support |
|---|---|
| Active Directory (via LDAP) | Supported for Unisphere web GUI |
| OpenLDAP | Supported for Unisphere web GUI |
| LDAPS (LDAP over TLS) | Recommended; requires the AD/LDAP server certificate to be trusted by VMS |
| SAML / SSO | Not natively supported; manage access via LDAP group mapping |

### Configuring LDAP in Unisphere

1. Log in to Unisphere for VPLEX (`https://<VMS_IP>/`) with a local administrator account.
2. Navigate to **Settings → Authentication → Directory Services**.
3. Click **Add** and enter:

| Field | Value |
|---|---|
| Directory service type | Active Directory or LDAP |
| Server address | FQDN or IP of domain controller / LDAP server |
| Port | 389 (LDAP) or 636 (LDAPS) |
| Base DN | e.g., `DC=example,DC=com` |
| Bind DN | Service account DN, e.g., `CN=vplex-bind,OU=ServiceAccounts,DC=example,DC=com` |
| Bind password | Service account password |
| User search base | OU containing VPLEX users |
| User attribute | `sAMAccountName` (AD) or `uid` (OpenLDAP) |
| Group search base | OU containing VPLEX groups |

4. Test the LDAP connection before saving.
5. Map LDAP groups to VPLEX roles under **Settings → Authentication → Roles**.

### Group-to-Role Mapping

| LDAP Group | VPLEX Role | Permissions |
|---|---|---|
| `vplex-admins` | Administrator | Full read/write access |
| `vplex-operators` | Monitor | Read-only; no configuration changes |
| `vplex-automation` | Service | CLI access via local account only |

**Recommendation**: maintain at least one local administrator account that is not dependent on LDAP, for break-glass access when AD is unavailable.

## Audit Logging

All VPLEX management actions are logged on the VMS. These logs are the authoritative audit trail for change management and incident investigation.

| Log | Path | Content |
|---|---|---|
| vplexcli command history | `/var/log/VPlex/cli/vplexcli.log` | Every CLI command with timestamp and result |
| VPLEX management events | `/var/log/VPlex/vplexmanagement.log` | Configuration changes, director events, health state changes |
| Unisphere web access | `/var/log/VPlex/` | HTTP access log including authenticated user |
| VMS OS auth log | `/var/log/secure` or `/var/log/auth.log` | SSH login attempts, PAM events |

### Forwarding Logs to SIEM

Configure syslog forwarding from VMS to the centralised SIEM immediately after deployment:

```bash
# On VMS (as admin), create /etc/rsyslog.d/vplex-siem.conf:
# Forward all VPLEX logs to the SIEM
if $programname == 'vplexcli' then @<SIEM_IP>:514
if $programname == 'vplexmanagement' then @<SIEM_IP>:514
*.* @<SIEM_IP>:514

# Apply the configuration
systemctl restart rsyslog
```


```text title="Expected output"
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Job for rsyslog.service failed because the control process exited with error code.` | Validate rsyslog syntax with `rsyslog -N1` before restarting, as malformed rules in vplex-siem.conf will prevent the service from starting. |
    | `Cannot assign requested address` | Replace `<SIEM_IP>` with an actual IP address (e.g., `192.168.1.100`) and verify network connectivity to the SIEM server with `ping <SIEM_IP>`. |
    | `Permission denied` | Run the entire configuration block with `sudo` or as the root user, since `/etc/rsyslog.d/` requires elevated privileges. |
Verify log ingestion in the SIEM within 24 hours of configuration. Set up SIEM alerts for:

- Multiple failed SSH login attempts to VMS (brute-force indicator)
- Storage view creation or deletion (host access changes)
- Consistency group detach or suspend events (potential I/O impact)
- Director hardware fault events

## Session Management

| Setting | Recommendation |
|---|---|
| SSH session timeout | Ask Dell support which timeout settings are supported for your version. Don't edit `sshd_config` using this page |
| Unisphere session timeout | Configure via Unisphere → Settings → Session; set to 15–30 minutes for production |
| Concurrent sessions | Limit concurrent SSH sessions to VMS to reduce exposure; enforce via PAM if required |
| MFA for SSH | Configure if the PAM infrastructure supports it (e.g., Duo PAM module); not natively provided by VPLEX |
---

## Related Reference

- [Standard LDAP Integration](../../../../../security/ldap-integration/index.md) — field reference, service account standards, TLS requirements, and connectivity testing
- [Standard SAML Configuration](../../../../../security/saml-configuration/index.md) — SP/IdP setup, Azure AD and Okta steps, attribute mapping, and security requirements

---

## See also

- [Vplex — Access Control](../access-control/)
- [Vplex — Hardening](../hardening/)
- [Vplex — Encryption](../encryption/)
