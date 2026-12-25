---
tags:
  - servicenow
  - lifecycle
description: "Decommission a server: find who still uses it, archive data, switch off and wait, remove access, monitoring, backup and DNS, delete only after approval."
---
# System Decommission Procedure

<div class="kb-summary">
Shut down a server for good, in steps that can be undone. Only the last one can't.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

q: "Who still\nuses it?"
a: "Archive data"
o: "Switch off"
w: "Wait 2 to\n4 weeks"
r: "Remove from\nall systems"
d: "Delete"

q -> a -> o -> w -> r -> d
w -> o: "somebody calls:\nswitch on again"
```

## 1. Who still uses it?

Ask the owner **and** look. On Linux, over at least one month end:

```bash
ss -Htn state established | awk '{print $3, $4}' | sort | uniq -c | sort -rn | head -20
last -n 20
sudo ls -l /var/spool/cron/ /etc/cron.d/; systemctl list-timers
```

- [ ] Relationships in the CMDB
- [ ] Firewall logs: who connects to it?
- [ ] DNS aliases that point to it
- [ ] Service accounts and scheduled jobs on **other** servers that need it
- [ ] Certificates and licenses bound to it

## 2. Data

| Question | Who decides |
|---|---|
| Must it be kept, for how long (tax, contracts, medicine)? | Data owner, legal |
| Is there a legal hold? | Legal |
| In which format can it still be read in 10 years? | Data owner |
| Personal data that must be deleted? | Data protection |

Archive, then **test-restore and read it**. Approval in writing.

## 3. Switch off and wait

1. Switch off its alerts, or you'll be called at night.
2. Shut it down. Don't delete anything. For a VM, also turn off automatic start.
3. **Wait two to four weeks, over at least one month end.** If somebody calls, it's back in five minutes.
4. Note in the CMDB and at the VM: *off since …, CHG…, may be deleted from …, contact …*

## 4. Remove it everywhere

After the waiting time:

- [ ] Load balancer, cluster
- [ ] Monitoring, log collection
- [ ] Backup: take it out of the job. **Existing backups stay** as long as they must be kept
- [ ] Directory: disable the computer account, delete it 30 days later
- [ ] Vault: accounts of this server
- [ ] **Its keys on other servers**: `authorized_keys`, API keys, service accounts
- [ ] Certificates: revoke if the key could get into other hands
- [ ] Firewall rules. If the address is given to somebody else, they'd get the old access
- [ ] DNS, in both directions, and aliases
- [ ] Automation: inventory, Terraform
- [ ] Licenses and [support contract](../../asset-inventory/support-contracts/index.md)

```powershell
Disable-ADAccount -Identity 'APP01$'
```

## 5. Delete

### Virtual machine

!!! danger "Delete commands removed: deleting a VM can't be undone"
    They deleted the VM and its disks without asking for confirmation. Before anyone deletes a VM, check its exact name and ID with a second person. Make sure the backup has been test-restored, nothing else uses its disks, no legal hold applies, and the data owner has approved it in writing. This is a general safety rule, not a vendor procedure.

### Cloud

!!! danger "Delete commands removed: they could delete live systems and data"
    Some skipped the confirmation, and deleting a cloud instance can delete its disks too. Before anyone deletes one, check its exact ID, account and region or zone with a second person. Make sure its data is backed up and test-restored, no legal hold applies, and the data owner has approved it in writing. This is a general safety rule, not a vendor procedure.

Look afterward for what's left and still costs money: disks, addresses, snapshots, load balancers.

### Physical server

Erase the disks and dispose of them with proof: [Hardware Lifecycle](../../asset-inventory/hardware-lifecycle/index.md#erase-disks).

## 6. Finish

- [ ] CI is *Retired*, asset is *Retired* with *Disposed*, *Sold* or similar. **Don't delete the entries**
- [ ] Documentation and network plans changed
- [ ] Change closed, with the date until which backups are kept

## Sources

- [Asset states](https://www.servicenow.com/docs/r/it-asset-management/asset-management/t_SettingAssetStatesAndSubstates.html)
- [Disable-ADAccount](https://learn.microsoft.com/powershell/module/activedirectory/disable-adaccount)

## See also

- [Asset Cleanup and Decommission](../../asset-inventory/cleanup/index.md)
- [Inventory — Hardware Lifecycle](../../asset-inventory/hardware-lifecycle/index.md)
