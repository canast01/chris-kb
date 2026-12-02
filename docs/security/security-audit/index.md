---
tags:
  - security
description: "Security Audit Procedure reference covering Audit Types, Scope Definition, Configuration Audit Checks, Patch Compliance Check, Vulnerability Scan Review..."
---
# Security Audit Procedure

<div class="kb-summary">
Security Audit Procedure reference covering Audit Types, Scope Definition, Configuration Audit Checks, Patch Compliance Check, Vulnerability Scan Review and 3 more sections.
</div>

<div class="kb-grid">
  <a class="kb-card" href="operations/">
    <div class="kb-card-icon">⚙️</div>
    <div class="kb-card-title">Operations</div>
    <div class="kb-card-desc">Audit types, configuration checks, evidence collection, findings documentation</div>
  </a>
</div>

## Audit Types

| Type | Frequency | Scope |
|---|---|---|
| Internal configuration audit | Quarterly | Server hardening, patch levels, access controls |
| Access review audit | Quarterly / semi-annual | User and service account permissions |
| Vulnerability scan review | Monthly | Open findings from scan tools |
| Log audit | Monthly | Audit log completeness and retention |
| Backup / DR audit | Semi-annual | Backup job success, restore test records |
| External / penetration test | Annual | Infrastructure and application scope |

## Scope Definition

Before starting, document:
- **In scope:** specific systems, environments, or controls being reviewed
- **Out of scope:** explicitly excluded systems
- **Reference standard:** ISO 27001 Annex A / CIS Controls / PCI-DSS Requirement X
- **Reviewer:** internal or third-party auditor

## Configuration Audit Checks

**Linux server hardening:**
```bash
# SSH hardening
grep -E "^PermitRootLogin|^PasswordAuthentication|^Protocol|^MaxAuthTries" /etc/ssh/sshd_config

# Password policy
cat /etc/security/pwquality.conf
grep -E "^PASS_MAX_DAYS|^PASS_MIN_DAYS|^PASS_MIN_LEN" /etc/login.defs

# Firewall active
systemctl is-active firewalld || systemctl is-active ufw

# Auditd running
systemctl is-active auditd

# SUID/SGID files (unexpected ones are a finding)
find / -perm /6000 -type f -not -path "/proc/*" 2>/dev/null | sort
```


```text title="Expected output"
PermitRootLogin no
PasswordAuthentication no
Protocol 2
MaxAuthTries 3
# /etc/security/pwquality.conf
minlen = 14
dcredit = -1
ucredit = -1
ocredit = -1
lcredit = -1
PASS_MAX_DAYS   90
PASS_MIN_DAYS   1
PASS_MIN_LEN    14
active
active
/usr/bin/sudo
/usr/bin/passwd
/usr/bin/chsh
/usr/bin/chfn
/usr/sbin/usernetctl
/usr/sbin/netreport
/usr/bin/at
...
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `grep: /etc/ssh/sshd_config: No such file or directory` | Verify SSH is installed with `apt install openssh-server` or `yum install openssh-server` and the sshd_config file exists. |
    | `cat: /etc/security/pwquality.conf: No such file or directory` | Install libpam-pwquality with `apt install libpam-pwquality` or `yum install libpam-pwquality`. |
    | `find: '/proc/sys/kernel/debug': Permission denied` | Run the command with `sudo` to avoid permission errors on restricted directories. |
**Windows server hardening:**
```powershell
# Audit policy settings
auditpol /get /category:*

# Password policy
Get-ADDefaultDomainPasswordPolicy | Select-Object MinPasswordLength, PasswordHistoryCount, MaxPasswordAge, LockoutThreshold

# SMBv1 disabled
Get-SmbServerConfiguration | Select-Object EnableSMB1Protocol

# RDP settings
Get-ItemProperty -Path 'HKLM:\System\CurrentControlSet\Control\Terminal Server' -Name fDenyTSConnections

# Local administrators group membership
Get-LocalGroupMember -Group "Administrators"
```

## Patch Compliance Check

```bash
# RHEL/CentOS — list available security updates
yum check-update --security 2>/dev/null | grep -v "^$"

# Ubuntu/Debian
apt list --upgradable 2>/dev/null | grep -i security
```

```powershell
# Windows — missing updates
Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 10

# Or query WSUS/Windows Update
(New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher().Search("IsInstalled=0 and Type='Software' and IsHidden=0").Updates |
  Select-Object Title, MsrcSeverity
```

## Vulnerability Scan Review

```bash
CA=/path/to/scanner-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Example: pull Nessus / Tenable findings via API (requires API key)
curl --cacert "$CA" -X GET "https://<scanner>/scans/<scan_id>/hosts" \
  -H "X-ApiKey: accessKey=<ak>;secretKey=<sk>" | jq '.hosts[] | {hostname,score,critical,high}'
```


```text title="Expected output"
{
  "hostname": "web-prod-01.internal",
  "score": 8.9,
  "critical": 2,
  "high": 5
}
{
  "hostname": "db-primary-02.internal",
  "score": 7.2,
  "critical": 0,
  "high": 3
}
{
  "hostname": "app-cache-03.internal",
  "score": 9.1,
  "critical": 3,
  "high": 8
}
{
  "hostname": "lb-edge-01.internal",
  "score": 5.4,
  "critical": 0,
  "high": 1
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Invalid JSON` | Verify the API key credentials are correct and the scan_id exists by testing with `curl --cacert "$CA" -H "X-ApiKey: ..." https://<scanner>/scans` first. |
    | `curl: (401) Unauthorized` | Confirm the accessKey and secretKey values are URL-encoded and match the active API credentials in the Tenable console. |
Review cadence:
- **Critical findings** — remediate within 15 days
- **High findings** — remediate within 30 days
- **Medium findings** — remediate within 90 days

## Audit Evidence Collection

| Control | Evidence | Command / Location |
|---|---|---|
| SSH root login disabled | sshd_config export | `grep PermitRootLogin /etc/ssh/sshd_config` |
| MFA enforced | Azure AD Conditional Access policy export | Azure Portal → Entra ID → Security → Conditional Access |
| Privileged access audited | Event log exports (4624, 4728) | Windows Event Log → Security |
| Encryption at rest | Storage config screenshot / export | Array vendor console |
| Patch levels | Patch scan report | Vulnerability scanner |

## Findings Documentation

```markdown
Finding ID:      AUDIT-2026-001
Severity:        High
Control:         CIS Control 4 — Controlled Use of Admin Privileges
Description:     Three user accounts have Domain Admin rights with no documented business justification.
Evidence:        Get-ADGroupMember output — see attachment
Risk:            Excessive privilege increases blast radius of credential compromise
Remediation:     Remove unjustified Domain Admin memberships; document approval for remaining
Owner:           IT Operations
Due Date:        2026-06-01
Status:          Open
```

## Audit Close-Out Checklist

- [ ] All in-scope systems reviewed
- [ ] Findings documented with severity, evidence, and owner
- [ ] Critical and High findings acknowledged by system owners
- [ ] Remediation timeline agreed and tracked in ITSM
- [ ] Audit report drafted and reviewed
- [ ] Exceptions documented with risk acceptance sign-off
- [ ] Report distributed to management and stored in audit archive
