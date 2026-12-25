---
tags:
  - servicenow
  - lifecycle
description: "Rollback: choose the way back that loses the least data, protect the present state, steps for each kind, checks afterward, and questions for the data owner."
---
# Rollback Procedure

<div class="kb-summary">
Going back can erase newer data. So first protect what is there now, then decide on the way back.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

!!! danger "Rollback commands removed: they could erase newer data"
    The old steps overwrote databases and restored a whole VM without protecting the current data. **Don't use saved or printed copies.** Uninstalling an update or changing settings can also cause an outage, so use the vendor's guide for your exact version.

```d2
direction: down

f: "Change failed"
d: "Was data written\nsince the change?"
s: "Go back:\nconfiguration, package"
p: "Protect the new data,\nask its owner"
r: "Restore to a separate\nsystem and check"
b: "Go back"

f -> d
d -> s: "no"
d -> p: "yes"
p -> r -> b
```

## First, always

1. Inform the incident lead, the data owner and, if needed, the vendor.
2. Stop further changes. Pause automatic deletion of backups and snapshots, with the backup team.
3. **Save the present state**, even if it's broken: logs, configuration, database. You need it to find the cause, and for data that only exists there.
4. Ask: what was entered since the change? Can it be entered again?
5. Say who decides, and who may stop.

## Which way loses the least?

From top to bottom. Take the first one that solves it:

| Way | What's lost |
|---|---|
| Switch the function off again (*feature flag*) | Nothing |
| Load balancer back to the old servers | Nothing, if both use the same data |
| Correct the setting | Nothing |
| Earlier package version | Nothing, if the data format is the same |
| Repair data in the database with a script | Only what the script touches |
| Snapshot of the VM | **Everything** on the VM since then |
| Restore from the backup | **Everything** since the last backup |

## Watch out with

- **Snapshots:** all disks go back, also the database and logs. Several VMs that work together must go back to the **same** time.
- **Domain controllers and clusters:** the others know newer data. Follow the vendor's instructions.
- **Databases:** if possible, restore under a **new name**, compare, then switch over.
- **Interfaces:** the other side has already received data. After going back, it's sent twice, or is missing.
- **Terraform and other automation:** go back in Git too. Otherwise the next run installs the error again.

## Example: package and configuration

```bash
sudo cp -a /etc/nginx "/root/nginx-failed-$(date +%Y%m%d-%H%M)"      # protect the present state
sudo dnf history list nginx                                          # which step was it?
sudo dnf history info <number>
sudo dnf history undo <number>                                       # shows everything first, then asks
sudo nginx -t && sudo systemctl restart nginx
```

`undo` only works if the old package is still in the repository. Read the list before you answer `y`: it can also remove other packages.

## Afterward

- [ ] Application **and data** checked by their owners. A running service doesn't prove that the data is right
- [ ] Data entered since then has been added again
- [ ] Interfaces checked
- [ ] Monitoring green, backup runs
- [ ] Backups, snapshots and logs are kept until data owner and incident lead agree
- [ ] Change closed as *Unsuccessful*, incident connected
- [ ] Cause found **before** the next attempt

If a check fails or you aren't sure: stop and get help. Don't start another restore on top.

## Sources

- [DNF: history](https://dnf.readthedocs.io/en/latest/command_ref.html)

## See also

- [Backout Plan](../../change-management/backout-plan/index.md)
- [Root Cause Analysis Template](../../templates/rca-template/index.md)
