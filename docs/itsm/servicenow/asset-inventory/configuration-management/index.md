---
tags:
  - servicenow
  - cmdb
description: "Configuration management: how ServiceNow recognizes devices, health scores, stale and duplicate entries, desired state audits, and finding drift on Linux and Windows."
---
# Inventory — Configuration Management (CMDB)

<div class="kb-summary">
Two questions: does the CMDB show what really exists? And is each server set up the way it should be?

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

r: "Reality:\nservers, network"
d: "Discovery and\nother sources"
i: "Recognize:\nnew or known?"
c: "CMDB"
h: "Health check"

r -> d -> i -> c -> h
h -> d: "correct\nthe source"
```

## How entries get in

All sources should go through the **Identification and Reconciliation Engine** (IRE):

- **Identification rules** decide whether a device is already there, for example by its serial number. This prevents duplicates.
- **Reconciliation rules** decide which source may write which field. For example, Discovery may write the memory size, but only a person the owner.

If you write directly with an import or the Table API, you bypass this. That's the most common reason for duplicates. For scripts there's the *Identification and Reconciliation* API.

## Health

**CMDB Workspace** → health dashboards. ServiceNow measures three things:

| Score | Contains |
|---|---|
| Correctness | Duplicates, orphans, stale entries |
| Completeness | Required and recommended fields are filled |
| Compliance | Result of your audits |

**Stale** means: not updated for 60 days. That's the standard rule, and it can be set for each class under **CI Class Manager** → class → **Health** → **Correctness**. For servers that are discovered daily, 14 days makes more sense.

## Clean up

1. **Fix the source first.** Otherwise the same entries are back tomorrow.
2. Duplicates: **Configuration** → **Identification/Reconciliation** → **De-duplication Tasks**. One entry stays, and its relationships are merged.
3. Stale entries: first check whether the device still exists. Maybe only the credentials for Discovery have expired.
4. Don't delete, but set to *Retired*. Old incidents and changes point to it. For many at once: *CMDB Data Manager*.

## Is the server set up as it should be?

ServiceNow compares entries in the CMDB with rules (*Desired State*). The servers themselves are checked by tools such as Ansible:

```bash
# Only show differences, change nothing
ansible-playbook -i inventory/production site.yml --check --diff --limit <group>
```

`--check` can't predict everything: tasks with `command` or `shell` are skipped.

**Linux:** which files of packages were changed?

```bash
rpm -Va --nomtime | grep -v ' c '     # without configuration files
rpm -Va --nomtime | grep ' c '        # only configuration files
sudo aide --check                     # compares with the last good state
```

`S` means size, `5` contents, `M` rights, `U` owner. A changed **program** that nobody updated is a case for the security team.

**Windows:**

```powershell
Get-WindowsFeature | Where-Object Installed | Select-Object -ExpandProperty Name | Sort-Object | Set-Content .\features-now.txt
Compare-Object (Get-Content .\features-good.txt) (Get-Content .\features-now.txt)
```

If there's a difference: either somebody changed it without a change request, or your template is out of date. **Don't overwrite it blindly.** Ask first.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Server is there twice | Import without IRE, or no serial number (cloned VM) | Fix the source, then de-duplicate |
| Many stale entries at once | Discovery failed | Check MID Server and credentials |
| Values jump back and forth | Two sources write the same field | Reconciliation rule |

## Sources

- [Identification rules](https://www.servicenow.com/docs/r/servicenow-platform/configuration-management-database-cmdb/c_IdentificationRules.html)
- [Health scores](https://www.servicenow.com/docs/r/servicenow-platform/configuration-management-database-cmdb/r_CMDBHealthMetrics.html)
- [Stale rules](https://www.servicenow.com/docs/r/servicenow-platform/configuration-management-database-cmdb/t_CreateCMDBHealthStaleRule.html)
- [Desired State](https://www.servicenow.com/docs/r/servicenow-platform/configuration-management-database-cmdb/c_DesiredState.html)

## See also

- [CMDB Data Quality and Management](../cmdb/index.md)
- [Cleanup](../cleanup/index.md)
