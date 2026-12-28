---
tags:
  - reference
  - vmware
description: "The first ten minutes of an outage: what to check, in which order, and who to call."
---
# Emergency Checks

<div class="kb-summary">
The first minutes of an outage. Only look, find out how big it is, and call for help early.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Big outage"
b: "Raise a major incident.\nOne person leads"
c: "What still works?"
d: "Several systems down?" {shape: diamond}
e: "Check power, network\nand shared storage"
f: "Go to the page\nfor that system"
g: "What changed\njust before?"
h: "Decide the next step,\nand write it down"

a -> b
b -> c
c -> d
d -> e: yes
d -> f: no
e -> g
f -> g
g -> h
```

!!! danger "Don't restart things to see if it helps"
    You can lose logs, stop VMs that still run, and make data worse. First find out what is broken.

## Check in this order

| | Check | If it's bad |
|---|---|---|
| 1 | Do users and VMs work? | [Incident response](../../operations/runbooks/incident-response.md) |
| 2 | Power, cooling and core network | Data center and network team |
| 3 | Hosts connected? | [Host down](decision-tree-host-down.md) |
| 4 | Datastores there, and not full? | [Datastore problems](../../operations/troubleshooting/datastore-inaccessible.md) |
| 5 | vSAN objects available? | [vSAN disk failure](../../topics/scenarios/vsan-disk-component-failure.md) |
| 6 | vCenter opens? | [vCenter is down](../../topics/scenarios/vcenter-down.md). **VMs keep running without it** |
| 7 | Time and DNS right? | [Time problems](../../topics/scenarios/ntp-drift-sso-certificate.md) |
| 8 | Is there a good backup? | [Backup failure](../../operations/runbooks/backup-failure.md) |

## Could it be an attack?

Files with strange names, unknown accounts, deleted backups, or many VMs stopped at once? **Call the security team now.** Don't restart, delete or restore anything until they agree.

## Who to call

| Problem | Call |
|---|---|
| vSAN data unavailable, vCenter or NSX down | Broadcom support |
| VxRail | Dell support |
| Server hardware | The server vendor |
| Storage array | Storage team and the vendor |
| Network | Network team |

Have the [escalation checklist](escalation-checklist.md) ready.

## Fast map

| Problem | Look here first |
|---|---|
| A VM doesn't start | Free space, host resources, HA admission control, a locked file |
| vMotion fails | [vMotion failing](../../topics/scenarios/vmotion-failing.md) |
| Datastore full | [Datastore full](../../topics/scenarios/datastore-full-capacity-alarm.md) |
| Nobody can log in | [Login problems](../../operations/troubleshooting/login-access-issue.md) |
| VxRail upgrade failed | [Don't retry it](../../topics/scenarios/vxrail-lcm-upgrade-failure.md) |
