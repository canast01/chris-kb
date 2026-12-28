---
tags:
  - esxi
  - scenarios
  - vmware
  - vsphere-8
description: "An ESXi host shows a purple screen: save the evidence, get the VMs back, and find the cause before the host returns."
---
# PSOD — ESXi Kernel Panic

<div class="kb-summary">
A host shows a purple screen. Save the evidence, get the VMs back, and find the cause.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

A purple screen means that ESXi stopped itself to protect the data. **All VMs on this host have stopped.**

```d2
direction: down

a: "Purple screen"
b: "Take a screenshot\nof all the text"
c: "Did HA restart\nthe VMs?"
d: "Wait for\n'Disk dump successful'"
e: "Restart the host into\nmaintenance mode"
f: "Collect logs\nand core dump"
g: "Hardware or\ndriver?" {shape: diamond}
h: "Replace the part"
i: "Update driver\nand firmware"

a -> b
a -> c
b -> d
d -> e
e -> f
f -> g
g -> h: hardware
g -> i: software
```

## Step 1: Get the VMs back

HA restarts them on other hosts by itself. Check it in **Cluster → Monitor → Events**: [how](vm-inaccessible-ha-failover.md#step-2-what-did-ha-do). You don't have to wait for the broken host.

## Step 2: Save the screen

Open the server's remote console (iDRAC, iLO) and take a screenshot of **all** the text. **Don't reset the host yet.**

| Part of the screen | Tells you |
|---|---|
| First lines | ESXi version and build |
| Error text | What went wrong. Examples are in [KB 343033](https://knowledge.broadcom.com/external/article/343033) |
| Lines with addresses | The parts of ESXi that were running. A driver name here is a hint |
| Last lines | Whether the memory dump was saved |

## Step 3: Wait for the dump

Wait until you see `Disk dump successful`. It can take **up to an hour** ([KB 337182](https://knowledge.broadcom.com/external/article/337182)). Then restart the host by hand.

If the dump failed, take the screenshot and restart anyway.

## Step 4: Keep the host empty

When it is back, put it into [maintenance mode](../../operations/runbooks/esxi-host-maintenance.md) at once. Otherwise DRS moves VMs back to a host that may fail again.

## Step 5: Collect the evidence

1. Hardware log from iDRAC or iLO, from the hour before the crash.
2. In vCenter: right-click the host, then **Export System Logs** ([KB 319493](https://knowledge.broadcom.com/external/article/319493)).
3. The dump file:

    ```bash
    ls -l /var/core/vmkernel*
    cd /var/core && esxcfg-dumppart -L /var/core/<vmkernel-zdump-file>
    tail -100 vmkernel-log.*
    ```

The end of that log shows the crash ([KB 310769](https://knowledge.broadcom.com/external/article/310769)).

## Step 6: Find the cause

| You see | Likely cause | Do this |
|---|---|---|
| `Machine Check`, `MCE`, `MCA` | Hardware: CPU, memory, bus ([KB 367928](https://knowledge.broadcom.com/external/article/367928)) | Case with the server vendor |
| Memory or PCI errors in the hardware log | Hardware | Case with the server vendor |
| A network or storage driver name | Driver or firmware | Search the error text, version and driver name at [Broadcom](https://knowledge.broadcom.com/) |
| Anything else | A bug in ESXi | Search the same way, then open a case |

Check driver **and** firmware in the [Broadcom Compatibility Guide](https://compatibilityguide.broadcom.com/). They must match as a pair.

On VxRail, install drivers only with the VxRail update: [VxRail upgrade failure](vxrail-lcm-upgrade-failure.md).

## Step 7: Return the host

Take it back only when the cause is repaired, or when support agrees. **One crash is already a reason to look.** Without a repair it can happen again.

## Verify

- [ ] All VMs run, and their owners have checked them
- [ ] vSAN has finished rebuilding
- [ ] The cause is known, or a case is open with all files attached
- [ ] Other hosts with the same hardware and driver were checked too

## See also

- [ESXi Host Failure Runbook](../../operations/runbooks/host-failure.md)
- [Evidence Collection](../../operations/runbooks/evidence-collection.md)
- [Scenarios](index.md)
