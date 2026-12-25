---
tags:
  - servicenow
  - maintenance-windows
  - change-management
description: "Checks before a maintenance window: the day before and the last hour, commands for Linux and Windows, backup, access, and when to say no."
---
# Pre-Maintenance Checks

<div class="kb-summary">
One day before, you can still solve problems. One hour before, you can only postpone.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

d: "Day before:\nstill time to repair"
h: "Last hour"
g: "Go"
n: "Postpone"

d -> h
h -> g: "all good"
h -> n: "one no"
```

## The day before

- [ ] Change is approved, no new conflicts
- [ ] Latest backup worked, **and a restore has been tested** in the last months
- [ ] Files are on the server, checksum compared
- [ ] Plan was read by a second person
- [ ] Access works for everybody: VPN, admin account, console, vault
- [ ] Somebody from the department will test, name and phone known
- [ ] Vendor case is open, if needed
- [ ] Announcement was sent

Does the server already have a problem? Then the maintenance finds it, at the worst moment. Look:

=== "Linux"

    ```bash
    systemctl --failed
    df -h -x tmpfs -x devtmpfs
    df -i -x tmpfs -x devtmpfs | awk 'NR==1 || $5+0 > 80'
    journalctl -p err -b --no-pager | tail -20
    uptime
    findmnt --verify
    ```

    `findmnt --verify` checks `/etc/fstab`. An error there can stop the server from starting.

=== "Windows"

    ```powershell
    Get-Service | Where-Object { $_.StartType -eq 'Automatic' -and $_.Status -ne 'Running' }
    Get-Volume | Where-Object DriveLetter | Select-Object DriveLetter, @{N='FreeGB'; E={[math]::Round($_.SizeRemaining/1GB)}}
    Get-WinEvent -FilterHashtable @{ LogName='System'; Level=1,2; StartTime=(Get-Date).AddDays(-1) } -MaxEvents 20
    (Get-CimInstance Win32_OperatingSystem).LastBootUpTime
    ```

    Services with a delayed or triggered start may be stopped. That's normal for some.

**Hasn't been restarted for more than half a year?** Then plan a restart *before* the change, as its own step. Otherwise you don't know whether an error comes from the change or was there before.

## The last hour

- [ ] Monitoring is green, no incident on neighboring systems
- [ ] No backup or large job is running
- [ ] Everybody is there, call is open
- [ ] Values before the change are recorded: [Change Validation](../../change-management/change-validation/index.md)
- [ ] Snapshot or saved configuration is there
- [ ] Time for the decision to go back is written where all can see it

## Go or no-go

| Situation | Decision |
|---|---|
| All good | Go |
| Backup failed or is missing | **No** |
| Second way in doesn't work | **No**, for network and firewall |
| Somebody important is missing, no deputy | **No** |
| Alert on the same service | **No**, until it's explained |
| Alert somewhere else | Look at it, then decide |
| Approval is missing | **No** |

Postponing costs an email. Tell everybody at once, and give a new date if you have one.

## Sources

- [Process a change request](https://www.servicenow.com/docs/r/it-service-management/change-management/t_ProcessAChangeRequest.html)
- [findmnt](https://man7.org/linux/man-pages/man8/findmnt.8.html)

## See also

- [Maintenance Window Execution](../execution/index.md)
- [Upgrade Readiness](../../lifecycle/upgrade-readiness/index.md)
