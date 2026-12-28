---
tags:
  - scenarios
  - vmware
  - vsan
description: "The vSAN witness host is gone: why the VMs still run, how to bring it back, and how to replace it."
---
# vSAN Witness Unreachable

<div class="kb-summary">
The witness of a two-node or stretched vSAN cluster is gone. The VMs still run, but a second failure stops them.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

The witness holds a vote, no VM data. Without it the VMs **keep running**, but the cluster has no reserve. Repair it soon, and don't touch the data hosts until then.

```d2
direction: down

a: "Witness unreachable"
b: "Are both data hosts\nor sites healthy?" {shape: diamond}
c: "Incident.\nSupport case"
d: "Does the witness\nrun?" {shape: diamond}
e: "Start it"
f: "Repair the network"
g: "Can not be repaired?\nReplace the witness"
h: "Wait for the resync"

a -> b
b -> c: no
b -> d: yes
d -> e: no
d -> f: yes
e -> h
f -> h
e -> g: fails
g -> h
```

## Step 1: Check the risk

On a data host:

```bash
esxcli vsan debug object health summary get
esxcli vsan cluster get
```

- **`inaccessible` is 0:** the VMs are safe for now. Continue
- **`inaccessible` is above 0:** more than the witness is gone. Open a support case

!!! danger "Until the witness is back"
    Don't restart a data host, and don't put one into maintenance mode. In a two-node cluster, that can stop **all** VMs on vSAN.

## Step 2: Does the witness run?

The witness is usually a VM that runs ESXi. It runs on **another** cluster.

- **It's off:** find out why, then start it. Give it a few minutes
- **It's on, but disconnected in vCenter:** [host disconnected](esxi-host-disconnected.md)
- **It's on and connected:** the vSAN network is the problem. Go to step 3

Also ask if somebody put it into maintenance mode, or patched it.

## Step 3: Repair the network

On a data host, find the adapter that carries the witness traffic, then test:

```bash
esxcli vsan network list
vmkping -I <vmk> -d -s 1472 <witness-vsan-ip>
esxcli network ip route ipv4 list
esxcli vsan cluster unicastagent list
```

| Check | If it's wrong |
|---|---|
| No route to the witness network | Add a static route on **each** data host **and** on the witness ([KB 448609](https://knowledge.broadcom.com/external/article/448609)) |
| UDP 12321 is blocked | Open it both ways. A ping alone doesn't prove this ([KB 326958](https://knowledge.broadcom.com/external/article/326958)) |
| MTU differs | Use the same MTU, or a separate adapter for witness traffic ([KB 410552](https://knowledge.broadcom.com/external/article/410552)) |
| Slow link | The delay must stay below 200 ms, or 500 ms for two-node clusters ([KB 315546](https://knowledge.broadcom.com/external/article/315546)) |
| Address missing in the list | The list must hold every member except the host itself |

When the network works, the witness joins again by itself.

## Step 4: Replace the witness

If it can't be repaired, a new one is quick, because it holds no VM data ([KB 384420](https://knowledge.broadcom.com/external/article/384420)):

1. Download the witness appliance with the **same ESXi build** as the data hosts. If there is none, take a lower build and update it.
2. Deploy it **outside** this vSAN cluster, and add it to vCenter as a host outside of any cluster.
3. Set up its vSAN network and the static routes.
4. Assign it:
    - Stretched cluster: **Configure → vSAN → Fault Domains → Change**
    - Two nodes: right-click the cluster, **vSAN → Assign Shared Witness**
5. In Skyline Health, select **Repair objects immediately**, or wait. vSAN creates the witness data again.

## Do you have to change the repair timer?

Usually not. The *Object Repair Timer* (60 minutes) decides when vSAN starts to rebuild missing parts. In a two-node cluster there is no other place to rebuild them.

If support asks you to change it, use **Configure → vSAN → Services → Advanced Options**, wait 180 seconds before other work, and set it back to 60 afterwards ([KB 327031](https://knowledge.broadcom.com/external/article/327031)).

## Verify

- [ ] `esxcli vsan cluster get` shows all members, with the witness, on every host
- [ ] All objects are healthy, and nothing is resyncing
- [ ] Skyline Health has no red results. Select **Retest**

## Prevent it

- Never run the witness on the cluster that it protects
- Set an alarm for the witness. The VMs don't show that it's gone
- Tell the network team that this link matters
- Update the witness together with the data hosts

## See also

- [Stretched cluster: sites disconnected](vsan-stretched-cluster-split-brain.md)
- [vSAN Degraded Objects](../../operations/runbooks/vsan-degraded-objects.md)
- [vSAN disk or component failure](vsan-disk-component-failure.md)
- [Scenarios](index.md)
