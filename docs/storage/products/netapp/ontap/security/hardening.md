---
tags:
  - netapp
  - security
description: "Security hardening for ONTAP focuses on reducing attack surface, enforcing strong authentication, encrypting management and data traffic, and enabling comprehensive audit logging."
---
# ONTAP — Hardening

<div class="kb-summary">
Security hardening for ONTAP focuses on reducing attack surface, enforcing strong authentication, encrypting management and data traffic, and enabling comprehensive audit logging. Apply this baseline to all production clusters at build and validate quarterly.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

## Before you begin

- **Access:** the `admin` role on the cluster
- **Way back:** save the current settings first, and keep a second way to sign in. Security settings can lock you out
- **Test:** try it on one test system first, and get approval for the real one

---

## Hardening Control Layers

![Hardening Control Layers](../../../../../assets/storage-netapp-ontap-security-hardening-mermaid-svg.svg)

## Hardening Checklist

### Authentication and Access

- [ ] Password authentication disabled for `admin` account; SSH public key only
- [ ] Built-in `diag` account locked: `security login lock -username diag`
- [ ] All service/automation accounts use minimum-privilege custom RBAC roles
- [ ] No shared accounts; each administrator has an individual named account
- [ ] SSH idle session timeout configured: `system timeout modify -timeout 10` (value is in minutes)
- [ ] SSH host key type restricted to Ed25519 or RSA-4096+

### Protocol Security

- [ ] TLS 1.2 minimum enforced for HTTPS management: `security config modify -supported-protocols TLSv1.3,TLSv1.2`
- [ ] Telnet and RSH disabled: `security protocol show` confirms both are `false`
- [ ] SNMPv1 and SNMPv2c community strings deleted; SNMPv3 only
- [ ] SMB1 disabled on all CIFS SVMs: `vserver cifs options modify -smb1-enabled false`
- [ ] SSH ciphers restricted to AES-CTR and AES-GCM variants; weak ciphers removed

### Encryption

- [ ] NVE or NAE enabled on all volumes containing sensitive or regulated data
- [ ] External KMIP key manager configured (OKM acceptable for non-regulated environments)
- [ ] AutoSupport configured for HTTPS delivery (not HTTP or SMTP)
- [ ] SnapMirror relationships using TLS encryption (ONTAP 9.6+ default)

### Auditing and Monitoring

- [ ] Admin action audit logging enabled and confirmed active: `security audit log show`
- [ ] EMS log forwarding to SIEM configured
- [ ] AutoSupport delivering successfully to NetApp; proxy configured if required
- [ ] FPolicy configured on production NAS SVMs for file access auditing if required by compliance
- [ ] EMS email alerts configured for CRITICAL and ERROR severity events

### Network

- [ ] Cluster management LIF on a dedicated management VLAN; not reachable from untrusted networks
- [ ] Firewall rules restrict cluster management LIF access to authorized management hosts only
- [ ] Intercluster LIFs are on a dedicated VLAN separate from data LIFs
- [ ] No data LIFs on the management VLAN

---

## Authentication Hardening

### Disable Admin Password Authentication


!!! danger "Command that removed the admin account's password login over SSH removed"
    The reminder to test the SSH key was only a comment. Pasting the whole block skipped the test, so **it could block the admin account from signing in over SSH**. If anyone used it, keep any open admin session open. Test SSH key sign-in from a **separate** session, and check that another approved administrator can sign in. **If you're locked out, don't restart or reset anything.** Contact NetApp support. Before any change, use NetApp's guide for your version. Get approval, test the key **and** another way to sign in, and agree how you'd recover. This is general safety guidance, not a vendor procedure.

```bash
# Show the admin account's sign-in methods and SSH keys
security login show -user-or-group-name admin
security login publickey show -username admin
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

### Lock Diagnostic Accounts

```bash
# Lock the built-in diag account
security login lock -username diag -vserver <cluster-name>

# Verify it is locked
security login show -user-or-group-name diag -fields is-account-locked
# Expected: is-account-locked: true
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: This operation is not permitted: User "admin" does not have permission to execute the command "security login lock"` | Confirm your user account has the "admin" or equivalent security role by running `security login show -user-or-group-name <your-user>`. |

### Session Timeout

```bash
# Set CLI session idle timeout to 10 minutes (-timeout is in minutes; 0 disables)
system timeout modify -timeout 10

# Verify timeout
system timeout show
```


```text title="Expected output"
system timeout show: output varies; see
https://docs.netapp.com/us-en/ontap-cli/system-timeout-show.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | Timeout far longer than expected | `-timeout` is in minutes, not seconds (`-timeout 10` = 10 minutes; `0` disables the timeout) per the [system timeout modify reference](https://docs.netapp.com/us-en/ontap-cli/system-timeout-modify.html). |

### Account Lockout Policy

ONTAP locks a **local** account after 5 wrong passwords in a row, unless someone changed that. The setting belongs to the role:

```bash
security login role config show -role admin -fields max-failed-login-attempts,lockout-duration
```

NetApp lists `lockout-duration` as outdated. With the value `0`, the lock lasts **1 hour**.

**Keep a second admin account,** because someone could lock the first one on purpose.

- Look for failed sign-ins: `event log show -message-name security.invalid.login`
- Use LDAP/AD-integrated accounts where lockout is enforced at the IdP
- For local accounts, review `security audit log show` for repeated failed attempts

---

## Protocol Hardening

### TLS Hardening

```bash
# Enforce TLS 1.2 minimum for HTTPS management interfaces
security config modify -supported-protocols TLSv1.3,TLSv1.2

# Verify current TLS configuration
security config show

# For highest security environments, enforce TLS 1.2 only on both interfaces
security config modify -supported-protocols TLSv1.3,TLSv1.2

# Verify with an external SSL test
openssl s_client -connect <cluster-mgmt-ip>:443 -tls1_1
# Should fail if TLS 1.2 minimum is properly enforced
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `security config modify` rejected | `-supported-protocols` is an advanced-privilege parameter (run `set -privilege advanced` first); valid values are TLSv1.3, TLSv1.2, TLSv1.1, TLSv1, SSLv3 per the [security config modify reference](https://docs.netapp.com/us-en/ontap-cli/security-config-modify.html). |

### SSH Cipher Hardening

```bash
# Restrict SSH to strong ciphers (remove CBC mode ciphers)
security ssh modify \
    -vserver <cluster-name> \
    -ciphers aes256-ctr,aes192-ctr,aes128-ctr,aes256-gcm@openssh.com,aes128-gcm@openssh.com \
    -mac-algorithms hmac-sha2-256,hmac-sha2-512

# Verify SSH settings
security ssh show -vserver <cluster-name>
```

### Disable Legacy Protocols

```bash
# Disable Telnet
security protocol modify -application telnet -enabled false

# Disable RSH
security protocol modify -application rsh -enabled false

# Verify both are disabled
security protocol show
```

### Disable SMB1

```bash
# Disable SMB1 (vulnerable to EternalBlue and similar exploits)
vserver cifs options modify -vserver <svm> -smb1-enabled false

# Verify SMB1 is disabled
vserver cifs options show -vserver <svm> -fields smb1-enabled
# Expected: smb1-enabled: false

# Enable SMB signing (prevents man-in-the-middle attacks on SMB traffic)
vserver cifs security modify -vserver <svm> -is-signing-required true
```

---

## SNMP Hardening

```bash
# Delete all SNMPv1/v2c community strings
system snmp community delete -community-name public
system snmp community delete -community-name private

# Confirm no community strings remain
system snmp community show
# Expected: no entries

# Create an SNMPv3 user (USM); ONTAP prompts for the authentication protocol
# and password, then the privacy protocol (aes128) and password
security login create -user-or-group-name snmpv3monitor -application snmp -authentication-method usm

# Add the monitoring server as an SNMPv3 trap host
system snmp traphost add -peer-address <monitoring-server-ip> -usm-username snmpv3monitor

# Verify SNMP configuration
system snmp show
security login show -application snmp
system snmp traphost show
```


```text title="Expected output"
system snmp community delete -community-name public
(no output — command completes silently)
system snmp community delete -community-name private
(no output — command completes silently)
system snmp community show
(no entries)

security login create -user-or-group-name snmpv3monitor -application snmp -authentication-method usm
Enter the authoritative entity's EngineID [local EngineID]:
Which authentication protocol do you want to choose (none, md5, sha, sha2-256, sha512) [none]:
(vendor example prompts; source:
https://docs.netapp.com/us-en/ontap/networking/configure_snmpv3_users_in_a_cluster.html)

system snmp show / system snmp traphost show: output varies; see
https://docs.netapp.com/us-en/ontap-cli/system-snmp-show.html
https://docs.netapp.com/us-en/ontap-cli/system-snmp-traphost-show.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: entry already exists.` | Verify the community string or user does not already exist before creation; use `system snmp community show` or `security login show -application snmp` to check. |

---

## AutoSupport Security

AutoSupport transmits cluster telemetry to NetApp and optionally to internal addresses. Ensure HTTPS is used and that proxy configuration is in place if direct internet access is not available from the cluster management network.

```bash
# Set all nodes to use HTTPS for AutoSupport delivery
system node autosupport modify -node * -transport https

# Configure a proxy if the cluster management LIF cannot reach the internet directly
system node autosupport modify -node * -proxy-url http://proxy.example.local:8080

# Set the internal notification address for callhome events
system node autosupport modify -node * -noteto ops-storage@corp.local

# Verify HTTPS connectivity to NetApp AutoSupport endpoints
system node autosupport check show

# Test AutoSupport delivery
system node autosupport invoke -node * -type test

# Confirm test message was delivered
system node autosupport history show -node *
# Look for status: sent-successful
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: system node autosupport history show displays status: sent-failed` | Check the AutoSupport destination email address is correct and review logs with `system node autosupport history show -node <node> -fields subject,status,error` to identify the delivery failure reason. |

---

## Audit and SIEM Forwarding

### Admin Action Audit Log

All CLI, System Manager, and API operations by authenticated users are recorded in the ONTAP administrative audit log. This is enabled by default and cannot be disabled.

```bash
# View recent administrative audit events
security audit log show

# Filter by username
security audit log show -username admin

# Filter by timestamp (vendor example format)
security audit log show -timestamp "Mon Jan 03 18:37:05 2022"

# Filter by command text
security audit log show -input "security login*"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | No match for a timestamp filter | Use the `-timestamp` date format shown in the [security audit log show reference](https://docs.netapp.com/us-en/ontap-cli/security-audit-log-show.html). |

### EMS Syslog Forwarding to SIEM

```bash
# Create a syslog destination for your SIEM
event notification destination create \
    -name siem-dest \
    -syslog <siem-server-ip>

# Create an event notification filter for CRITICAL and ERROR events
event filter create -filter-name critical-errors
event filter rule add -filter-name critical-errors -type include -severity critical
event filter rule add -filter-name critical-errors -type include -severity error
event filter rule add -filter-name critical-errors -type include -severity alert

# Create the notification linking filter to destination
event notification create \
    -filter-name critical-errors \
    -destinations siem-dest

# Verify notification configuration
event notification destination show
event notification show
```

### File Access Audit (ONTAP Audit Framework)

For NAS environments requiring file access audit logging (SOX, HIPAA, PCI-DSS):

```bash
# Configure file access auditing on an SVM
# First create a volume to store audit logs
volume create -vserver <svm> -volume audit_logs -aggregate <aggr> -size 50G -junction-path /audit_logs

# Configure the audit framework
vserver audit create \
    -vserver <svm> \
    -destination /audit_logs \
    -events file-ops,cifs-logon-logoff \
    -format xml \
    -rotate-size 50MB \
    -rotate-schedule-minute 0 \
    -rotate-schedule-hour 0 \
    -rotate-schedule-dayofweek 0

# Enable auditing
vserver audit enable -vserver <svm>

# Verify audit configuration
vserver audit show -vserver <svm>
# Audit logs are written as files to the -destination path (see vserver audit create)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid event type "file-ops"` | Use valid event types such as `file-ops`, `cifs-logon-logoff`, `cap-staging`, or `file-share` separated by commas without spaces. |

---

## RBAC Hardening for Service Accounts

Automation tools, monitoring agents, and backup software should never use the full `admin` role. Create dedicated roles with minimum required permissions.

### Read-Only Monitoring Role

```bash
# Create a monitoring role with no access by default
security login role create \
    -role monitoring-ro \
    -cmddirname "DEFAULT" \
    -access none \
    -vserver <cluster-name>

# Grant read-only access to specific command directories
security login role create -role monitoring-ro -cmddirname "version" -access readonly
security login role create -role monitoring-ro -cmddirname "cluster show" -access readonly
security login role create -role monitoring-ro -cmddirname "storage aggregate show" -access readonly
security login role create -role monitoring-ro -cmddirname "volume show" -access readonly
security login role create -role monitoring-ro -cmddirname "snapmirror show" -access readonly
security login role create -role monitoring-ro -cmddirname "network interface show" -access readonly
security login role create -role monitoring-ro -cmddirname "system health alert show" -access readonly
security login role create -role monitoring-ro -cmddirname "storage disk show" -access readonly
security login role create -role monitoring-ro -cmddirname "event log show" -access readonly

# Create the monitoring service account
security login create \
    -user-or-group-name svc-monitoring \
    -application ssh \
    -authentication-method publickey \
    -role monitoring-ro \
    -vserver <cluster-name>

# Add the monitoring service's public key
security login publickey create \
    -username svc-monitoring \
    -index 0 \
    -publickey "ssh-ed25519 AAAA...monitoring-service-key"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: "monitoring-ro" already exists.` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `Error: User "svc-monitoring" already exists.` | Something may be using this account, so keep it. Find out what uses it, then reuse it if it's the right one, or choose a new name. |

### SnapCenter / Backup Role

```bash
# Create a backup role for SnapCenter or Veeam with snapshot and SnapMirror access
security login role create -role backup-role -cmddirname "DEFAULT" -access none
security login role create -role backup-role -cmddirname "version" -access readonly
security login role create -role backup-role -cmddirname "volume snapshot" -access all
security login role create -role backup-role -cmddirname "snapmirror" -access all
security login role create -role backup-role -cmddirname "volume show" -access readonly
security login role create -role backup-role -cmddirname "volume clone" -access all
security login role create -role backup-role -cmddirname "lun show" -access readonly

security login create \
    -user-or-group-name svc-snapcenter \
    -application http \
    -authentication-method password \
    -role backup-role \
    -vserver <cluster-name>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Role "backup-role" already exists.` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `User "svc-snapcenter" already exists.` | Something may be using this account, so keep it. Find out what uses it, then reuse it if it's the right one, or choose a new name. |

---

## Compliance Mode and Audit Readiness

For regulated environments (PCI-DSS, HIPAA, FedRAMP, ISO 27001):

| Control | ONTAP Feature | Command |
|---|---|---|
| Data encryption at rest | NVE / NAE / NSE | `volume show -fields encryption-state` |
| Data encryption in transit | TLS 1.2+, NFS Kerberos krb5p | `security config show` |
| Access control and least privilege | Custom RBAC roles | `security login role show` |
| Multi-factor authentication | SAML SSO with MFA at IdP | `security saml-sp show` |
| Audit logging | ONTAP audit log + vserver audit | `security audit log show` |
| Log forwarding to SIEM | EMS syslog notifications | `event notification destination show` |
| Key management | External KMIP | `security key-manager external show` |
| FIPS 140-2 | ONTAP FIPS mode | `security config show -fields is-fips-enabled` |
| Vulnerability management | AutoSupport + Active IQ | `system node autosupport history show` |
| Change management | AutoSupport maintenance messages | `system node autosupport invoke -type all` |

---

## See also

- [Ontap — Authentication](../authentication/)
- [Ontap — Access Control](../access-control/)
- [Ontap — Encryption](../encryption/)
