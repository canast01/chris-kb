---
tags:
  - servicenow
  - lifecycle
description: "Upgrade readiness: read release notes, check versions and order, health of the system, backup and way back, and a go or no-go decision."
---
# Upgrade Readiness Checklist

<div class="kb-summary">
Most upgrades fail because of something that could have been read or checked beforehand. This is the list for it.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

r: "Read:\nrelease notes"
v: "Versions fit\ntogether?"
t: "Try it\non test"
h: "System healthy?"
b: "Way back?"
g: "Go or no-go"

r -> v -> t -> h -> b -> g
```

## 1. Read, two weeks before

- [ ] Release notes and *known issues*, for **each** version in between too
- [ ] Is a direct jump allowed, or is an intermediate version needed?
- [ ] What's no longer supported: old hardware, drivers, protocols, functions?
- [ ] Does the license still fit?
- [ ] How does the vendor say you go back? **Is it possible at all?**

## 2. Does everything fit together?

| Look at | Where |
|---|---|
| Server, network and storage adapters, firmware | Vendor's compatibility list |
| Storage, multipathing, backup, monitoring agent | Lists of **those** vendors |
| Database and application | Application vendor, in writing |
| Order of components | Vendor's upgrade guide |

On ESXi, for example, these values are needed for the list:

```bash
esxcli hardware platform get
esxcli network nic list
esxcli storage core adapter list
vmkchdev -l | grep -E 'vmnic|vmhba'      # IDs for the compatibility guide
```

Typical trap: the backup software doesn't support the new version yet. Then you have a new system without a backup.

## 3. Try it

On a copy or a test system, with the same steps and a clock. Everything you have to look up there belongs in the plan.

## 4. Is the system healthy?

An upgrade doesn't repair a sick system. The day before:

```bash
systemctl --failed
df -h / /var /boot
journalctl -p err -b --no-pager | tail -20
chronyc tracking | grep -E 'System time|Leap'
sudo dnf check 2>/dev/null || sudo apt-get check
```

- [ ] No failed services, no hardware alerts
- [ ] Enough room, also in `/boot`
- [ ] Clusters and replication are complete and level
- [ ] No restart pending from earlier updates

More: [Pre-Maintenance Checks](../../maintenance-windows/pre-checks/index.md).

## 5. Way back

- [ ] Backup from today, restore tested
- [ ] Snapshot, if the product allows it. For **vCenter, domain controllers, databases and clusters**, read the vendor's notes first
- [ ] Latest time for the decision is fixed: [Backout Plan](../../change-management/backout-plan/index.md)
- [ ] It's known from which step on there's no way back

A snapshot of a VM without memory, only after the check that there's enough free space:

```powershell
New-Snapshot -VM <vm> -Name "before CHG0031234" -Memory:$false -Quiesce:$true
Get-VM <vm> | Get-Snapshot | Select-Object Name, Created, SizeGB
```

It grows with each change on the VM. Plan its removal for 1 to 3 days later. **A snapshot isn't a backup:** it's on the same storage.

## 6. Go or no-go

| Question | Yes | No |
|---|---|---|
| All versions confirmed by the vendors? | | |
| Successful on test? | | |
| System healthy? | | |
| Backup and way back ready? | | |
| People and vendor reachable? | | |
| Change approved? | | |

One *no* means: postpone.

## Sources

- [Broadcom compatibility guide](https://compatibilityguide.broadcom.com/)
- [PowerCLI: New-Snapshot](https://developer.broadcom.com/powercli/latest/vmware.vimautomation.core/commands/new-snapshot)

## See also

- [Post-Upgrade Validation](../post-upgrade-validation/index.md)
- [Rollback Procedure](../rollback-procedure/index.md)
