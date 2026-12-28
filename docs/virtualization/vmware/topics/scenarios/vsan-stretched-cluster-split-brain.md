---
tags:
  - scenarios
  - vmware
  - vsan
description: "The two sites of a vSAN stretched cluster lost contact: what vSAN and HA do, what to check, and how to recover safely."
---
# vSAN Stretched Cluster — Sites Disconnected

<div class="kb-summary">
The two sites of a stretched cluster can not see each other. Find out which site runs, and repair the network.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

vSAN **prevents** a split-brain by itself. Each object needs more than half of its votes, so only one side can write. The danger starts when somebody **forces** the other side to run.

```d2
direction: down

p: "Preferred site"
s: "Secondary site"
w: "Witness\nthird site"

p <-> s: "link between the sites"
p <-> w: "vote"
s <-> w: "vote"
```

## What happens?

| What fails | What vSAN does |
|---|---|
| Link between the two sites | The witness joins the **preferred** site. That site continues |
| Preferred site is cut off from both | The witness joins the **secondary** site. That site continues |
| Witness, or the link to it | Both sites continue. Objects are noncompliant, but accessible |
| One site, **then** the witness | Objects stay accessible from vSAN 7.0 Update 3, with the policy *Site mirroring* |
| Several links **at the same time** | Objects can become inaccessible |

vSphere HA restarts the VMs of the lost site on the other one. Source: "What Are vSAN Stretched Clusters" and "Witness Host" in the [vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf).

A stretched cluster is built to survive **one** link failure at a time.

## Step 1: Who sees whom?

Run this on one host in **each** site, and on the witness:

```bash
esxcli vsan cluster get
```

Compare *Sub-Cluster Member Count* and the member list. Hosts with the same list are on the same side.

Then check **Skyline Health → Network → vSAN cluster partition**.

## Step 2: Test the network

Find the vSAN and witness adapters, then test between the sites and to the witness:

```bash
esxcli vsan network list
vmkping -I <vmk> -d -s 1472 <ip-of-the-other-side>
```

With jumbo frames (MTU 9000), use `-s 8972`. If the small test works and the large one fails, the MTU is wrong somewhere on the path.

| Also check | Why |
|---|---|
| UDP 12321 both ways | Heartbeats ([KB 430705](https://knowledge.broadcom.com/external/article/430705)) |
| UDP/TCP 12345 and 23451, TCP 2233 | Cluster service and data ([KB 430705](https://knowledge.broadcom.com/external/article/430705)) |
| Static routes | Needed if the witness is in another subnet ([KB 448609](https://knowledge.broadcom.com/external/article/448609)) |
| Same MTU for data and witness | Or a separate adapter for witness traffic ([KB 410552](https://knowledge.broadcom.com/external/article/410552)) |

Call the network team **now**, with these results. The repair is almost always there.

## Step 3: While the sites are apart

- **Leave the VMs to HA.** Check what it restarted: [how](vm-inaccessible-ha-failover.md#step-2-what-did-ha-do)
- Tell the owners which site is running
- Open a support case if objects are inaccessible on **both** sides

!!! danger "Don't force the other site to run"
    - Don't create a new cluster, or remove hosts or the witness from this one, to make VMs start.
    - Don't change the preferred site during the failure.
    - Don't restore VMs under the same name while the originals may still run.

    If both sites write to the same VM, one side's changes are lost.

## Step 4: When the link is back

vSAN copies the changes to the other site by itself. Watch **Monitor → vSAN → Resyncing Objects**, or:

```bash
esxcli vsan debug resync summary get
```

Wait until it has finished. Until then: no maintenance, no policy changes, no updates.

Then move the VMs back to their normal site. With DRS and site rules, this can happen by itself. Check that the network can carry it.

## Verify

- [ ] Every host shows the same members in `esxcli vsan cluster get`
- [ ] All objects are healthy, and nothing is resyncing
- [ ] Skyline Health has no red results, also for the stretched cluster
- [ ] VMs run on their normal site
- [ ] The cause is written down

## Prevent it

- Put the witness on a **third** site, with its own network path to each site
- Use two separate links between the sites
- Use DRS groups and rules, so that each VM has a home site
- Test a site failure every year

## See also

- [vSAN witness unreachable](vsan-witness-unreachable.md)
- [vSAN Degraded Objects](../../operations/runbooks/vsan-degraded-objects.md)
- [Network validation](../../operations/runbooks/network-validation.md)
- [Scenarios](index.md)
