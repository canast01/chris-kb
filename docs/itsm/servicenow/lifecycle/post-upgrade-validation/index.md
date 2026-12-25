---
tags:
  - servicenow
  - lifecycle
description: "Post-upgrade validation: checks for Linux, Windows, ESXi, applications, monitoring, speed and replication, then clean up snapshots safely."
---
# Post-Upgrade Validation

<div class="kb-summary">
After an upgrade: prove that the right version is running, that everything came back, and that it is as fast as before.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

v: "Version"
s: "Services"
a: "Application"
m: "Monitoring\nand backup"
p: "Speed"
o: "Accepted"

v -> s -> a -> m -> p -> o
```

Compare everything with the values from **before**: [Change Validation](../../change-management/change-validation/index.md).

## 1. System

=== "Linux"

    ```bash
    uname -r; cat /etc/os-release | head -2
    systemctl --failed
    journalctl -p err -b --no-pager | tail -20
    findmnt --verify
    needs-restarting -r 2>/dev/null || ls /var/run/reboot-required 2>/dev/null
    ```

=== "Windows"

    ```powershell
    Get-ComputerInfo | Select-Object OsName, OsVersion, OsBuildNumber
    Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 5
    Get-Service | Where-Object { $_.StartType -eq 'Automatic' -and $_.Status -ne 'Running' }
    ```

=== "ESXi"

    ```bash
    esxcli system version get
    esxcli system maintenanceMode get
    esxcli network nic list
    esxcli storage core path list | grep '^   State:' | sort | uniq -c
    ```

    Compare the number of paths with before. `dead` means that a path is missing.

## 2. Services and application

- [ ] All ports from before are listening again: `ss -tln`
- [ ] Signing in works, with a normal account and through the directory
- [ ] One real transaction, done by the department
- [ ] Interfaces: do files, messages and mails go in **and** out?
- [ ] Scheduled jobs are active

```bash
curl -fsS -o /dev/null -w '%{http_code}  %{time_total}s\n' https://app.example.com/health
```

If curl complains about the certificate: **don't skip the check with `-k`.** Is the address right? Is the certificate chain complete? Does this server know your company's root certificate?

## 3. Monitoring and backup

- [ ] All checks are green and **current**, not from before the upgrade
- [ ] Agents run and are supported with the new version
- [ ] A backup was made after the upgrade
- [ ] End the silence

## 4. Speed

Measure the same thing as before, at the same load:

```bash
for i in $(seq 10); do curl -fsS -o /dev/null -w '%{time_total}\n' https://app.example.com/health; done | sort -n | sed -n '5p;10p'
```

It shows the middle and the slowest value. After a database upgrade, it can be slower at first, until its statistics have been rebuilt. That should be over after the first day.

## 5. Replication

| System | Look |
|---|---|
| PostgreSQL | `SELECT client_addr, state, replay_lag FROM pg_stat_replication;` |
| NetApp | `snapmirror show -fields state,healthy,lag-time` |
| SQL Server | View `sys.dm_hadr_database_replica_states` |

## 6. Clean up, only after acceptance

!!! danger "Snapshot delete command removed"
    Don't delete snapshots in bulk, or just because of their age or name. Check each one with the app and backup teams, make sure no backup or other job needs it, and check free space. Combining a snapshot needs free space, so deleting one on a full datastore can make things worse. If space is low, get help from the storage and VMware teams first. Then use [the safe steps for one snapshot](../../../../virtualization/vmware/products/powercli/operations/procedures.md#remove-one-snapshot). This is a general safety rule, not a vendor procedure.

Keep the way back until the department has worked with it for one to three days. Some functions, such as a new format of the storage or the VM hardware, can't be undone. Turn them on **later, as their own change**.

## Acceptance

| Area | OK? | By, time |
|---|---|---|
| Version and services | | |
| Application, tested by the department | | |
| Monitoring and backup | | |
| Speed | | |
| Replication | | |
| CMDB: new version | | |

## Sources

- [ESXCLI reference](https://developer.broadcom.com/xapis/esxcli-command-reference/latest/)
- [PostgreSQL: pg_stat_replication](https://www.postgresql.org/docs/current/monitoring-stats.html)

## See also

- [Upgrade Readiness Checklist](../upgrade-readiness/index.md)
- [Rollback Procedure](../rollback-procedure/index.md)
