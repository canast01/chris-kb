---
tags:
  - troubleshooting
  - windows
search:
  boost: 2
description: "AD failures typically trace back to replication, DNS, time sync, or Kerberos. This page covers the most common failure categories with diagnostic commands."
---
# Active Directory — Common Issues

<div class="kb-summary">
AD failures typically trace back to replication, DNS, time sync, or Kerberos. This page covers the most common failure categories with diagnostic commands.

*Applies to: Windows Server 2019 / 2022*
</div>
![Active Directory — Common Issues](../../../../assets/compute-windows-server-active-directory-troubleshooting-comm.svg)

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
diagnostic_flow: "Diagnostic Flow" {shape: rectangle}
ad_failure_triage_flowchart: "AD Failure Triage Flowchart" {shape: rectangle}
replication_errors: "Replication Errors" {shape: rectangle}
common_replication_error_codes: "Common Replication Error Codes" {shape: rectangle}
dcdiag_tests: "Dcdiag Tests" {shape: rectangle}
kerberos_failures: "Kerberos Failures" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> diagnostic_flow: investigate
symptom -> ad_failure_triage_flowchart: investigate
symptom -> replication_errors: investigate
symptom -> common_replication_error_codes: investigate
symptom -> dcdiag_tests: investigate
symptom -> kerberos_failures: investigate
diagnostic_flow -> resolution
ad_failure_triage_flowchart -> resolution
replication_errors -> resolution
common_replication_error_codes -> resolution
dcdiag_tests -> resolution
kerberos_failures -> resolution
```

## Diagnostic Flow

```d2
direction: right

D1: "D1" {shape: rectangle}
R1: "Replication Errors" {shape: rectangle}
D2: "D2" {shape: rectangle}
R2: "Kerberos Failures" {shape: rectangle}
D3: "D3" {shape: rectangle}
R3: "Time Sync Issues" {shape: rectangle}
D4: "D4" {shape: rectangle}
R4: "Dcdiag Tests" {shape: rectangle}
D5: "D5" {shape: rectangle}
R5: "Event Log References" {shape: rectangle}
R6: "Common Replication Error Codes" {shape: rectangle}
S: "What is the symptom?" {shape: rectangle}

D1 -> R1
D2 -> R2
D3 -> R3
D4 -> R4
D5 -> R5
R1 -> R6
```

---

## Before you begin

- **Access:** Local Administrator or Domain Admin on target hosts
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

## AD Failure Triage Flowchart

```d2
direction: right

symptom: "AD / authentication failure reported" {shape: rectangle}
dnsCheck: "DNS resolving\nDC names correctly?" {shape: rectangle}
fixDNS: "Fix DNS:\nnltest /dsregdns\nipconfig /flushdns\ndcdiag /test:dns" {shape: rectangle}
timeCheck: "Time skew > 5 min\nbetween client and DC?" {shape: rectangle}
fixTime: "Fix time:\nw32tm /resync /force\nCheck PDC Emulator NTP source" {shape: rectangle}
kerbCheck: "Kerberos errors\n4768 / 4769 / 4771?" {shape: rectangle}
kerbTriage: "Check SPNs: setspn -X -F\nPurge tickets: klist purge\nVerify Kerberos enc policy" {shape: rectangle}
replCheck: "Replication errors\nin dcdiag / repadmin?" {shape: rectangle}
replTriage: "repadmin /showrepl\nrepadmin /replsummary\nSee replication error codes" {shape: rectangle}
servicesCheck: "Check DC services:\nNTDS / Netlogon / DNS / W32Time" {shape: rectangle}
validate: "Validate — retest authentication" {shape: rectangle}

symptom -> dnsCheck
dnsCheck -> fixDNS
dnsCheck -> timeCheck
timeCheck -> fixTime
timeCheck -> kerbCheck
kerbCheck -> kerbTriage
kerbCheck -> replCheck
replCheck -> replTriage
replCheck -> servicesCheck
fixDNS -> validate
fixTime -> validate
kerbTriage -> validate
replTriage -> validate
servicesCheck -> validate
```

## Replication Errors

AD replication failures cause inconsistent directory state across DCs. Start with `repadmin` to identify the scope.

```cmd
# Show replication status for all partners
repadmin /showrepl

# Show replication summary (good overview)
repadmin /replsummary

# Force replication from a specific source DC
repadmin /replicate dc02.corp.example.com dc01.corp.example.com "DC=corp,DC=example,DC=com"

# Force full sync from all partners
repadmin /syncall /Ade

# Show replication errors only
repadmin /showrepl * /csv > C:\repl-errors.csv
```

## Common Replication Error Codes

| Error Code | Meaning | Common Fix |
|---|---|---|
| 8453 | Replication access denied | Check AD permissions on NC head |
| 1722 | RPC server unavailable | Check firewall, DNS, DC connectivity |
| 8606 | Insufficient attributes | Usually lingering objects — confirm before removing anything |
| 8614 | Replication quarantine | DC offline too long — check tombstone lifetime |
| -2146893022 | Target principal name incorrect | Time skew or SPN issue |

## Dcdiag Tests

```cmd
# Full dcdiag run
dcdiag /c /v /f:C:\dcdiag-output.txt

# DNS-specific test
dcdiag /test:dns /v

# Connectivity test only
dcdiag /test:connectivity

# Run against a remote DC
dcdiag /s:dc02.corp.example.com /test:replications
```

## Kerberos Failures

Most Kerberos errors stem from time skew (>5 min), DNS, or SPN issues.

```cmd
# Check Kerberos tickets on a client
klist

# Purge Kerberos ticket cache
klist purge

# Check time difference between client and DC
w32tm /stripchart /computer:dc01.corp.example.com /samples:5

# List SPNs for a service account
setspn -L svc-webapp

# Find duplicate SPNs (common cause of Kerberos failures)
setspn -X -F
```

## Time Sync Issues

```cmd
# Check current sync status
w32tm /query /status

# Force resync
w32tm /resync /force

# Check time source hierarchy
w32tm /query /peers

# Configure a workstation to use the domain hierarchy
w32tm /config /syncfromflags:domhier /update
net stop w32time && net start w32time
```

## Event Log References

```powershell
# Check Directory Service log for replication errors
Get-WinEvent -LogName "Directory Service" |
    Where-Object {$_.Level -le 3} | Select-Object -First 20 TimeCreated, Id, Message

# Check System log for Netlogon errors
Get-WinEvent -LogName System -ProviderName Netlogon |
    Select-Object -First 20 TimeCreated, Id, Message

# Check for Kerberos errors in Security log
Get-WinEvent -LogName Security |
    Where-Object {$_.Id -in @(4768,4769,4771)} |
    Select-Object -First 20 TimeCreated, Id, Message
```

---

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable

---

## See also

- [Active Directory — Diagnostics](../diagnostics/)
- [Active Directory — Escalation](../escalation/)
- [Active Directory — Health Checks](../../operations/health-checks/)
