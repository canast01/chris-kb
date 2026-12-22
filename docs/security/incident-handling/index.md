---
tags:
  - security
description: "Security Incident Handling reference covering Severity Classification, Phase 1 — Identify and Triage, Phase 2 — Contain, Phase 3 — Investigate, Phase 4 —..."
---
# Security Incident Handling

<div class="kb-summary">
Security Incident Handling reference covering Severity Classification, Phase 1 — Identify and Triage, Phase 2 — Contain, Phase 3 — Investigate, Phase 4 — Eradicate and Recover and 3 more sections.
</div>

<div class="kb-grid">
  <a class="kb-card" href="operations/">
    <div class="kb-card-icon">⚙️</div>
    <div class="kb-card-title">Operations</div>
    <div class="kb-card-desc">Incident lifecycle, containment, eradication, recovery procedures</div>
  </a>
</div>

## Severity Classification

| Severity | Definition | Example | Response Time |
|---|---|---|---|
| P1 — Critical | Active breach, ransomware, data exfiltration in progress | Ransomware spreading, admin credential stolen | Immediate (call on-call now) |
| P2 — High | Confirmed compromise with limited scope, or high-confidence threat | Single workstation infected, phishing link clicked | 1 hour |
| P3 — Medium | Suspicious activity, potential threat, no confirmed impact | Anomalous login from foreign IP, port scan | Business day |
| P4 — Low | Informational security event, policy violation | Password policy violation, USB insertion | Within 1 week |

## Phase 1 — Identify and Triage

```bash
# Check for active suspicious processes (Linux)
ps aux | grep -E "nc|ncat|nmap|metasploit|mimikatz|powersploit"

# Recent logins from unusual IPs
last -n 50
grep "Failed password\|Accepted password" /var/log/auth.log | tail -50

# Windows — check for active remote sessions
query session /server:<hostname>
Get-EventLog -LogName Security -InstanceId 4624,4625 -Newest 50
```

## Phase 2 — Contain

**Network isolation (do not power off — preserve forensic state):**

```powershell
# Windows — disable NIC (keeps system running but disconnected)
Get-NetAdapter | Disable-NetAdapter -Confirm:$false

# Or block at firewall / network switch level
# Contact network team to port-isolate the switch port
```


!!! danger "Linux isolation commands removed"
    The old block allowed one management address, then dropped other **IPv4** traffic. This could also block traffic **inside the computer** and stop evidence collection. **It didn't change IPv6 rules**, so it might not have isolated the computer. **If someone used it, let the security team lead straight away.** Don't remove the rules, restart the computer, or assume it's isolated. Keep the logs and any working session. If people or services are affected, include the incident in your outage response.

**To isolate a computer during an attack:**

1. **Contact the security team straight away.** Don't wait for this page if the attack could spread. Let the team choose the fastest approved way to contain it.
2. Use an approved, tested security or network tool. Cover IPv4, IPv6, every network connection, and VPN and cloud access.
3. The team should collect important evidence safely. **Don't delay urgent containment unless they tell you to.** Don't delete files, restart the computer or turn it off unless they tell you to.
4. Check that access needed for the response still works, and that **all other traffic is really blocked**. Test from another system.
5. Check important services with their owners. Let the security team decide when it's safe to reconnect the computer.

This is general safety guidance. Your approved incident plan and the security team's instructions come first.

**CyberArk — rotate or suspend compromised accounts immediately:**
1. CyberArk PVWA → Accounts → locate account → Change password (immediate rotation)
2. For suspected account compromise: suspend account in AD and rotate all credentials

## Phase 3 — Investigate

**Windows event IDs to review:**

| Event ID | Meaning |
|---|---|
| 4624 | Successful logon |
| 4625 | Failed logon |
| 4648 | Logon with explicit credentials |
| 4720 | User account created |
| 4728 | Member added to security-enabled global group |
| 4740 | User account locked out |
| 7045 | New service installed |

```powershell
# Pull security events from last 4 hours
Get-WinEvent -FilterHashtable @{LogName='Security'; StartTime=(Get-Date).AddHours(-4)} |
  Where-Object {$_.Id -in @(4624,4625,4648,4720,4728,7045)} |
  Select-Object TimeCreated, Id, Message | Format-List
```

**Linux — audit log:**
```bash
# Recent sudo usage
grep sudo /var/log/auth.log | tail -50

# File access audit (if auditd running)
ausearch -k <audit-key> -ts recent

# Network connections at time of incident
ss -tnp
netstat -anp | grep ESTABLISHED
```

## Phase 4 — Eradicate and Recover

- Remove malicious files, scheduled tasks, persistence mechanisms
- Re-image if full compromise suspected (do not trust a compromised OS)
- Restore from known-good backup (verify backup pre-dates compromise)
- Apply patches that were exploited
- Reset all passwords for affected accounts and service accounts

## Phase 5 — Post-Incident

```markdown
Incident Report (template):
- Date/time detected:
- Date/time contained:
- Systems affected:
- Data at risk / confirmed exfiltrated:
- Root cause:
- Attack vector:
- Timeline:
- Actions taken:
- Lessons learned:
- Remediation items (with owners and due dates):
```

## Escalation Contacts

| Role | Contact | When to Escalate |
|---|---|---|
| Security Lead | _fill in_ | Any P1/P2 |
| CISO | _fill in_ | P1 — confirmed breach |
| Legal / Compliance | _fill in_ | Any data exfiltration risk |
| PR / Comms | _fill in_ | External disclosure required |
| Vendor TAC | _fill in_ | Platform-specific technical response |

## Key Notification Requirements

- **GDPR**: 72 hours from awareness of personal data breach to supervisory authority
- **PCI-DSS**: Notify card brands within 24 hours of suspected cardholder data compromise
- **Internal SLA**: Management notified within 1 hour of P1 identification
