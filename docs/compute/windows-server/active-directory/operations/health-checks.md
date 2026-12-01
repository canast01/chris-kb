---
tags:
  - operations
  - windows
description: "Daily operations centre on replication health and authentication event monitoring across all Domain Controllers."
---
# Active Directory — Health Checks

<div class="kb-summary">
Daily operations centre on replication health and authentication event monitoring across all Domain Controllers.

*Applies to: Windows Server 2019 / 2022*
</div>

```d2
direction: right

run_this_routine: "Run This Routine" {shape: rectangle}
verify: "Verify" {shape: rectangle}

run_this_routine -> verify
```

## Before you begin

- **Access:** Local Administrator or Domain Admin on target hosts
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

Run these commands each morning to verify Active Directory health before issues impact authentication or Group Policy delivery.

1. **DC replication status** — check for replication failures across all domain controllers:
   ```powershell
   repadmin /showrepl
   ```

2. **DC replication summary** — review fail count for all DCs:
   ```powershell
   repadmin /replsummary
   ```

3. **FSMO roles** — verify each FSMO role is on the expected DC:
   ```powershell
   netdom query fsmo
   ```

4. **DC services** — confirm critical services are running (repeat per DC):
   ```powershell
   Get-Service adws,dns,kdc,netlogon,w32tm | Select Name,Status
   ```

5. **AD replication queue** — should be empty or near-zero:
   ```powershell
   repadmin /queue
   ```

6. **SYSVOL replication (DFSR)** — check for no backlog:
   ```powershell
   dfsrdiag replicationstate
   ```

7. **DNS health** — all tests should return PASS:
   ```powershell
   dcdiag /test:dns /s:<dc-name>
   ```

8. **Time sync** — check Source and Stratum; offset should be less than 5 seconds:
   ```powershell
   w32tm /query /status
   ```

9. **DC connectivity** — verify network-level DC reachability:
   ```powershell
   dcdiag /test:connectivity /s:<dc-name>
   ```

10. **Event log errors (last 24h)** — surface recent Directory Service errors:
    ```powershell
    Get-WinEvent -ComputerName <dc> -MaxEvents 20 -FilterHashtable @{ LogName = 'Directory Service'; Level = 1, 2; StartTime = (Get-Date).AddDays(-1) }
    ```

---

 Run `repadmin /replsummary` and `dcdiag /test:replications` each morning to surface any replication failures before they impact authentication or Group Policy delivery. Review Windows Event Log on all DCs for Event ID 4625 (logon failures) and Event ID 4740 (account lockouts), and confirm SYSVOL share accessibility and DNS zone health before declaring a DC healthy.

**Daily checks:**

- `repadmin /replsummary` — replication health across all DCs
- `dcdiag /test:replications` — per-DC replication diagnostics
- Review Event IDs 4625, 4740, 4776 on all DCs
- Verify `\\domain\SYSVOL` and `\\domain\NETLOGON` are accessible
- Check DNS forward and reverse lookup zones for SOA and NS record integrity
- Confirm time synchronisation (PDC Emulator → reliable NTP source, all DCs within 5 minutes)

**Weekly checks:**

- `repadmin /showrepl` — full replication partner detail
- Review FSMO role holders with `netdom query fsmo`
- Confirm DC OS patch levels are current

---

## Linux Connectivity Check

Run from any Linux host joined to the domain or with network access to a DC:

```bash
# Verify AD DNS SRV records resolve (replace example.com with your domain)
nslookup -type=SRV _ldap._tcp.example.com
nslookup -type=SRV _kerberos._tcp.example.com

# Confirm LDAP port reachable on each DC
for DC in dc01.example.com dc02.example.com; do
  nc -zv "$DC" 389 && echo "$DC LDAP OK" || echo "$DC LDAP FAIL"
done
```

```text title="Expected output"
_ldap._tcp.example.com	service = 0 100 389 dc01.example.com.
_ldap._tcp.example.com	service = 0 100 389 dc02.example.com.
_kerberos._tcp.example.com	service = 0 100 88 dc01.example.com.
Connection to dc01.example.com 389 port [tcp/ldap] succeeded!
dc01.example.com LDAP OK
Connection to dc02.example.com 389 port [tcp/ldap] succeeded!
dc02.example.com LDAP OK
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Active Directory — Procedures](../procedures/)
- [Active Directory — CLI Reference](../cli-reference/)
- [Active Directory — Common Issues](../../troubleshooting/common-issues/)
