---
tags:
  - servicenow
  - cmdb
description: "CMDB cleanup: decide by age and kind, retire instead of delete, resolve duplicates with de-duplication tasks, and prevent them from coming back."
---
# Asset Cleanup and Decommission

<div class="kb-summary">
Remove old and duplicate entries so that the CMDB can be trusted, without losing the history of incidents and changes.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

Shutting down a real server is another page: [System Decommission](../../lifecycle/system-decommission/index.md). This one is about the **entries**.

```d2
direction: down

e: "Entry not seen\nfor a long time"
q: "Does the device\nstill exist?"
f: "Repair Discovery:\naccess, network"
r: "Set to Retired"
a: "Archive or delete\nlater, by a rule"

e -> q
q -> f: "yes"
q -> r: "no"
r -> a
```

## Before you clean up

- [ ] **Did Discovery run at all?** If hundreds are old at the same time, the cause is a password or a network, not the devices
- [ ] Are you allowed to do it, and does the owner of the class know?
- [ ] Export of the affected entries saved
- [ ] Tested with ten entries first

## Stale entries

| Last seen | Do |
|---|---|
| 14 days | Look why. Often switched off for a short time |
| 30 days | Ask the owner |
| 60 days | The standard rule in ServiceNow now counts it as *stale* |
| 90 days, owner agrees | *Retired* |

Exceptions: devices without a network, stock, emergency systems that are normally off. Give them their own rule for the class.

## Retire instead of delete

Old incidents, changes and contracts point to the entry. If you delete it, nobody knows anymore what they were about.

1. Set the status to *Retired*.
2. Check the relationships. Does something that's running still point to it?
3. Set the connected **asset** too: *Retired*, with *Disposed*, *Sold* and so on.

For large numbers and regular cleanup, there's the **CMDB Data Manager**: rules for retiring, archiving and deleting, with approval by the owners. Don't write your own script for it.

## Duplicates

1. **Configuration** → **Identification/Reconciliation** → **De-duplication Tasks**. Role to solve them: `sn_cmdb_admin`.
2. Compare: which entry has the serial number, the relationships, the tickets? **That one stays**, not simply the newest.
3. Use the wizard. It moves relationships and references to the one that stays.
4. Look at the result: incidents still connected?

In the **CMDB Workspace**, many tasks of the same kind can be solved with a template.

**Prevent them:** all imports go through identification rules. Cloned VMs need their own ID. Two sources with short and long names (`app01` and `app01.example.com`) need a rule.

## Each month

- [ ] New duplicates: zero is the goal
- [ ] Stale entries: number falls
- [ ] Entries without a class (only *Configuration Item* or *Computer*)
- [ ] Retired entries with open incidents

## Sources

- [Stale rules](https://www.servicenow.com/docs/r/servicenow-platform/configuration-management-database-cmdb/t_CreateCMDBHealthStaleRule.html)
- [De-duplication tasks](https://www.servicenow.com/docs/r/servicenow-platform/configuration-management-database-cmdb/t_ResolveDeDuplicationTask.html)
- [CMDB Data Manager](https://www.servicenow.com/docs/r/servicenow-platform/configuration-management-database-cmdb/cmdb-data-management.html)

## See also

- [Inventory — Configuration Management](../configuration-management/index.md)
- [Inventory — Hardware Lifecycle](../hardware-lifecycle/index.md)
