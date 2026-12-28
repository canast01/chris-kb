---
tags:
  - operations
description: "First steps in a virtualization incident: scope, stabilise, find the cause, recover and report."
---
# Incident Response Runbook

<div class="kb-summary">
Something is broken right now. Work from top to bottom, and write down the time of each step.

*Applies to: vSphere 7.x / 8.x. General good practice*
</div>

```d2
direction: right

a: "1. Scope"
b: "2. Tell people"
c: "3. Look for\nthe shared part"
d: "4. Fix or\nundo"
e: "5. Check"
f: "6. Review"

a -> b -> c -> d -> e -> f
```

## Before you begin

- **One person leads.** Another one writes the timeline
- **Change one thing at a time,** and note it
- **Security incident?** Unknown logins, encrypted files, deleted VMs or backups: **stop, call the security team, and don't reboot or delete anything**

## Step 1: Scope (first minutes)

- What exactly doesn't work, and since when?
- One VM, one host, one datastore, one cluster, or everything?
- Is it getting worse?
- What changed today?

## Step 2: Tell people

Open the ticket. Say what's affected, who works on it, and **when the next update comes**. Do this even if you don't know the cause.

## Step 3: Look for the shared part

| Affected | Start here |
|---|---|
| Only the vSphere Client | [vCenter Outage](vcenter-outage.md). VMs are probably fine |
| All VMs on one host | [ESXi Host Failure](host-failure.md) |
| VMs on one datastore | [Storage Path Validation](storage-path-validation.md) |
| VMs on vSAN | [vSAN Degraded Objects](vsan-degraded-objects.md) |
| VMs in one VLAN, or after a move | [Network Validation](network-validation.md) |
| One VM is slow | [Decision tree: slow VM](../../reference/quick-reference/decision-tree-vm-slow.md) |
| Logins fail everywhere | Time, DNS, Active Directory, [certificates](certificate-rotation.md) |

Look at **triggered alarms**, then at **Tasks and Events** from just before the start.

## Step 4: Fix it, or undo it

- If a change caused it, **undo the change**.
- Before a reboot, take screenshots and logs: [Evidence Collection](evidence-collection.md).
- Don't delete snapshots, files or VMs under pressure.
- No progress, or data at risk? **Open a support case early.** Use the [Escalation Checklist](../../reference/quick-reference/escalation-checklist.md).

## Step 5: Verify

- [ ] The **users** say that it works, not only the dashboard
- [ ] All hosts are connected, and HA is on
- [ ] No resync, no dead paths, no new alarms
- [ ] Anything that you switched off for the fix is on again
- [ ] The next backup works

## Step 6: Afterwards

Send the final message, close the ticket with the cause, and write the [review](rca-template.md) while everybody still remembers.

## See also

- [Emergency checks](../../reference/quick-reference/emergency-checks.md)
- [Evidence Collection](evidence-collection.md)
- [Runbooks](index.md)
