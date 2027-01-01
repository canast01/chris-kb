---
tags:
  - netapp
  - ontap
  - quick-start
description: "Your first hour with an ONTAP cluster that you take over: what it is, whether it is healthy, who uses it, and what to write down."
---
# ONTAP Day 1 — New Cluster Checklist

<div class="kb-summary">
Your first hour with a cluster that you take over: what is it, is it healthy, and who uses it?

*Applies to: ONTAP 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
w: "1. What is it?"
h: "2. Is it healthy?"
u: "3. Who uses it?"
r: "4. Could you get\nthe data back?"
n: "5. Write it down"
w -> h -> u -> r -> n
```

**In the first hour, only look.** All commands on this page read, and change nothing.

## Before you begin

- **Access:** your own account with the role `readonly`. Ask for `admin` later
- **Sign in** with SSH to the address of the cluster
- **People:** who looked after it before? Which changes are planned?

## 1. What Is It?

```bash
version
cluster show
system node show -fields node,model,serialnumber,uptime
system license show
vserver show -fields vserver,type,admin-state,operational-state,allowed-protocols
storage aggregate show -fields aggregate,node,state,size,usedsize,percent-used
```

- Do all nodes have the same version? `cluster image show`
- Is that version [still supported](../../storage/products/netapp/ontap/operations/install-upgrade.md#which-steps-are-allowed)?
- Is there a support contract for each serial number?

## 2. Is It Healthy?

Run the [Health Checks](../../storage/products/netapp/ontap/operations/health-checks.md). Write down everything that they show, **also the old problems**. Otherwise you'll look for the cause of something that was always there.

## 3. Who Uses It?

```bash
vserver nfs connected-clients show
vserver cifs session show
vserver iscsi session show
lun mapping show
event log show -severity EMERGENCY|ALERT|ERROR -time >7d
```

## 4. Could You Get the Data Back?

```bash
volume show -fields snapshot-policy,percent-used
snapmirror show -fields source-path,destination-path,state,healthy,lag-time
snapmirror list-destinations
system node autosupport history show
```

- **Which volumes have no snapshots and no copy?** Ask the owner whether that's right
- `snapmirror show` runs on the **destination**. On the source, use `snapmirror list-destinations`
- When was the last **restore test**?

## 5. Write It Down

| What | Where from |
|---|---|
| Name, address, place, serial numbers | `cluster show`, `system node show` |
| Version, and end of support | `version`, and NetApp's Support Site |
| Used space for each local tier | `storage aggregate show`. Do it again in a month, and you know how fast it grows |
| Important volumes, with their owner | Ask. ONTAP doesn't know |
| Who gets the alerts | `event notification show`, `system node autosupport show` |
| Where the admin password is kept | Password store. Change it, because other people know it |

## Verify

- You can say which apps stop if this cluster stops
- You get a test alert yourself
- Each problem from step 2 has a ticket

## See also

- [ONTAP Cheat Sheet](../cheat-sheets/ontap-cli.md)
- [Procedures](../../storage/products/netapp/ontap/operations/procedures.md)
- [Pure FlashArray Day 1](pure-flasharray-day1.md)
