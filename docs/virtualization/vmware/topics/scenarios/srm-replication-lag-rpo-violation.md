---
tags:
  - scenarios
  - vmware
  - srm
description: "vSphere Replication is behind its target: find out how old the copy is, why it is late, and how to catch up safely."
---
# Replication Lag and RPO Violation

<div class="kb-summary">
A VM's copy at the recovery site is older than allowed. Find out how old it is, find the cause, and let it catch up.

*Applies to: Site Recovery Manager 8.8 / Live Site Recovery 9.x and vSphere Replication, checked against Broadcom's guides*
</div>

The *RPO* is the most data, in time, that you accept to lose. With an RPO of 1 hour, the copy must never be older than 1 hour. An **RPO violation** means that it is. **If the main site fails now, you lose more than agreed.**

This page is for **vSphere Replication**. If your storage array does the replication, check it on the array.

```d2
direction: down

a: "RPO violation"
b: "How old is the copy?\nTell the owner"
c: "Which VMs?" {shape: diamond}
d: "One VM"
e: "All VMs of one host"
f: "Many VMs"
g: "Many changes, or\nfirst full sync"
h: "Replication network\nof that host"
i: "Link between the sites, target\nstorage or replication server"
j: "Fix the cause"
k: "Watch it catch up"

a -> b
b -> c
c -> d
c -> e
c -> f
d -> g
e -> h
f -> i
g -> j
h -> j
i -> j
j -> k
```

## Step 1: How bad is it?

In **Site Recovery → Replications**, look at the status and the **last sync** time of each VM. Also open **Site Pair → Issues**.

| Status | Meaning |
|---|---|
| **OK** | Replication is running |
| **OK (RPO violation)** | It runs, but too slowly |
| **Not Active** | It isn't running now. For example, the VM is powered off |
| **Error** | It stopped. Read the error first |

**Tell the app owner how old the copy is now.** They may want to delay risky work.

## Step 2: Find the pattern

| Pattern | Likely cause |
|---|---|
| One VM | It changes a lot of data, or its first full sync isn't finished |
| All VMs on **one host** | That host's network for replication |
| Many VMs since a certain time | The link, a firewall change, a new IP address, or full storage at the target |
| Every day at the same time | Backup jobs or batch jobs use the link |

## Step 3: Check the network

Classic replication traffic uses TCP **31031** and **32032** ([KB 388929](https://knowledge.broadcom.com/external/article/388929)). With *enhanced* replication, the data goes to the **ESXi hosts** at the other site instead of the replication server: see [the port list](../../products/vsphere-replication/architecture/ports.md). From the source host:

```bash
# Which VMkernel adapter carries replication? Look for vSphereReplication in the tags
esxcli network ip interface tag get -i vmk2

# Can it reach the other site? Use the replication server, or a target host for enhanced
vmkping -I vmk2 <target-ip>
```

Then search the source host for errors:

```bash
grep -i hbr /var/log/vmkernel.log | tail -30
tail -50 /var/run/log/hbr-agent.log
```

On the replication server, look in `/var/log/vmware/hbrsrv.log` for timeouts and "broken pipe" ([KB 388929](https://knowledge.broadcom.com/external/article/388929)).

Ask the network team if port 31031 or 32032 has a **low priority**. Traffic rules on the link can slow replication down ([KB 312689](https://knowledge.broadcom.com/external/article/312689)). Check for errors on the network cards too, at **both** sites ([KB 436606](https://knowledge.broadcom.com/external/article/436606)).

## Step 4: Check the target

- Does the target datastore have free space? Can the replication server reach it?
- Is the target storage slow?
- Is the replication server short of CPU or memory?

## Step 5: Is the link big enough?

You need this much, for all replicated VMs together:

> **data changed in one RPO period ÷ length of that period**

Example: 18 GB of changes in 1 hour is 18 × 8000 ÷ 3600 = **40 Mbit/s**, all the time, only for replication. Add room for peaks. See [KB 317503](https://knowledge.broadcom.com/external/article/317503).

If the link is too small, you have four choices ([replication statistics guide](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/8-8/vr-help-plug-in-8-8/monitoring-and-managing-replication-in-vsphere-replication/view-replication-reports-for-a-site/interpreting-replication-statistics-for-a-site.html)):

1. Get more bandwidth.
2. Switch on **network compression**: select the replication, then **Reconfigure** ([KB 404557](https://knowledge.broadcom.com/external/article/404557)). It uses more CPU.
3. Use a **longer RPO** for this VM. The owner must agree, because more data can be lost.
4. Stop replicating VMs that don't need it, with approval.

**A shorter RPO never fixes lag.** It makes it worse.

## Step 6: Catch up

When the cause is fixed, select the replication, then **Sync Now**. Watch the last sync time. A large backlog needs time, and uses the same link as the other VMs, so do the most important VMs first.

!!! danger "Don't remove the replication to start again"
    It can delete **your only copy** at the recovery site, and then needs a full sync. While it runs, you have no good copy. See [replication problems](../../products/vsphere-replication/operations/procedures.md#fix-a-replication-problem).

## Verify

- [ ] The status is **OK**, without a violation, for at least a few RPO periods
- [ ] The last sync time moves forward for **every** affected VM
- [ ] It stays OK during the busiest hour of the day
- [ ] The app owner knows that the risk is over

A sync that worked doesn't prove that the VM starts. For that, plan a [recovery test](dr-test-planned-failover.md).

## Prevent it

- Set an alarm for RPO violations, and send it to the people on call
- Choose the RPO for each app. One value for all VMs doesn't work
- Check the bandwidth again before you add VMs
- Tell backup and database teams when replication shares their link

## See also

- [DR test and planned failover](dr-test-planned-failover.md)
- [vSphere Replication Procedures](../../products/vsphere-replication/operations/procedures.md)
- [vSphere Replication Common Issues](../../products/vsphere-replication/troubleshooting/common-issues.md)
- [Scenarios](index.md)
