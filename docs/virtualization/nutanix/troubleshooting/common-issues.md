---
tags:
  - nutanix
  - troubleshooting
description: "Fix common Nutanix problems: CVM or host down, failed disk, full cluster, VM that won't start, VM without network, late replication, and Prism that doesn't open."
---
# Nutanix — Common Issues

<div class="kb-summary">
The problems you'll see most, what to check first, and what not to do.

*Applies to: AOS 7.x · AHV 10.x and 11.x*
</div>

---

## Before you begin

!!! danger "First, don't make it worse"
    - **Never restart or shut down a second CVM or host while one is down.** With redundancy factor 2, that can stop all VMs or lose data.
    - Don't stop the cluster or restart services to see if it helps.
    - Don't delete files on a CVM unless a Nutanix article tells you which ones.
    - VMs down or data not available? [Open a priority 1 case](../escalation/) now, and continue while you wait.

These commands only read:

```bash
cluster status | grep -v UP
ncli cluster get-domain-fault-tolerance-status type=node
ncli alerts list max-alerts=20
acli host.list
```

---

## Diagnostic Flow

```d2
direction: down

a: "What do you see?" {shape: diamond}
v: "VMs down or data\nnot available"
n: "A CVM or host\nis down"
f: "Storage full\nor read-only"
o: "One VM only"
p: "Only Prism\ndoesn't open"

a -> v
a -> n
a -> f
a -> o
a -> p

v2: "Priority 1 case now"
n2: "Leave other nodes alone.\nCheck power, console, network"
f2: "Free space, empty the\nRecycle Bin, call support"
o2: "Check the task error,\naffinity and network"
p2: "Try a CVM address,\ncheck cluster status"

v -> v2
n -> n2
f -> f2
o -> o2
p -> p2
```

---

## A CVM is down

**What happens:** VMs on that host keep running. Their storage goes through another CVM, so they may be slower.

1. Check that the other CVMs are up, and that only this one is down.
2. Is someone doing maintenance or an upgrade? Look at **Tasks** in Prism.
3. Can you reach the host? If yes, look at the CVM on the host's console. The host keeps the CVM's console messages in `/var/log/NTNX.serial.out.0`.
4. If the CVM is off and nobody is working on it, turn it on. On the AHV host, `virsh list --all` shows its name, and `virsh start <cvm-name>` starts it. This is the only VM you may start with `virsh`.
5. If it's on but doesn't answer, check its network, then open a case.

**After it's back:** wait until every service is **UP** and Data Resiliency is **OK**.

If a CVM is away for 30 minutes, the cluster takes it out of the metadata ring. After it returns, Prism may offer **Enable Metadata Store** in the details of that host. Read [the article](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA00e000000CsclCAC) first.

---

## A host is down

**What happens:** High availability starts its VMs on other hosts, when there's enough memory.

1. Check power, disks and errors on the server's management page (IPMI, iDRAC, iLO).
2. Check that the VMs have started elsewhere: `acli vm.list power_state=off`
3. Check the network switch. A host that lost its network looks the same as a dead one.
4. If the host starts again, wait for its CVM and for Data Resiliency **OK**.
5. For a hardware fault, open a case with the serial number.

More in [KB-10612](https://portal.nutanix.com/kb/10612).

---

## A disk has failed

**What happens:** the cluster rebuilds the lost copies on other disks.

1. Find the disk under **Hardware → Diagram**, and write down its serial number.
2. Check that Data Resiliency goes back to **OK**.
3. Open a case for a new disk.
4. Follow [Replace a failed disk](../../operations/procedures/#replace-a-failed-disk).

A disk can also go offline because of a cable or controller. When several disks in one node fail at the same time, don't replace them one by one. Call support. See [KB-1113](https://portal.nutanix.com/kb/1113).

---

## The cluster is nearly full

!!! danger "At 95% of the storage pool, the cluster becomes read-only"
    VMs then stop or show disk errors. Close to that point, open a priority 1 case and start to free space.

**Free space, in this order:**

1. Delete snapshots you don't need, also old ones from backup jobs and protection domains.
2. Delete VMs, clones and images that nobody uses. Check with the owner first.
3. Empty the **Recycle Bin**. Deleted VMs stay there for up to 24 hours. See how much it holds:

    ```bash
    recycle_bin -operation view
    ```

    Then use **Clear Recycle Bin** on the Storage page in Prism. After that, you can't get those VMs back from there.

4. Wait. A background job gives the space back, so it can take hours.
5. Move VMs to another cluster, or add nodes or disks.

**Only one container is full, but the pool has space?** Look at its **Advertised Capacity**. It limits the container. See [KB-2476](https://portal.nutanix.com/kb/2476). For a cluster without space, see [KB-2018](https://portal.nutanix.com/kb/2018).

---

## A VM doesn't start

Read the error in **Tasks** first.

| Message | Cause | Fix |
|---|---|---|
| `NoHostResources`, with affinity | The VM may only run on hosts that are full, down or no longer exist. Common after a restore or a removed node | Choose new hosts, or run `acli vm.affinity_unset <vm>` |
| `Host ... is not schedulable` | The host is in maintenance mode | Finish the maintenance, or start the VM elsewhere |
| `No host has enough available memory` | No single host has enough free memory | Move VMs to free up one host, or shut down VMs you don't need |
| `Could not reserve enough space to protect this VM` | High availability keeps memory free for a host failure | Free memory. Don't turn off the reservation as a routine fix |

See [KB-8673](https://portal.nutanix.com/kb/8673).

---

## A VM has no network

1. Is the network card connected? `acli vm.nic_list <vm>`
2. Is the VLAN right? `acli net.get <network>`
3. Do other VMs in the same VLAN **on the same host** work? And on **another host**?
4. Move the VM to another host. If it works there, the switch ports of the first host probably miss the VLAN.
5. Is the VLAN the **native VLAN** of the switch port? Then set the VLAN of the Nutanix network to `0`. See [the article](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA032000000TVwUCAW).
6. Check the address, gateway and firewall inside the VM, and any Flow Network Security policy.

---

## Replication is behind

```bash
ncli protection-domain list-replication-status
ncli remote-site list
```

| Check | Detail |
|---|---|
| Ports | **Every** CVM at one site must reach **every** CVM at the other site on TCP 2009 and 2020, in both directions, and ping must work |
| First copy | The first one is a full copy. Later ones wait or are skipped until it's done |
| Bandwidth | Compare the changed data per day with the link. Is there a limit set on the remote site? |
| Schedule | If the copy takes longer than the schedule, replicate less often |
| Space | The remote cluster needs free space |

Test a port from a CVM: `nc -zv <remote-cvm-ip> 2020`

---

## Prism doesn't open

1. Try the address of a CVM instead of the virtual IP: `https://<cvm-ip>:9440`
2. If that works, the virtual IP is the problem. Check for a second device with the same address.
3. If no CVM works, check port 9440 on the firewall, then `cluster status`.
4. If you can open the page but not sign in, see [Authentication](../../security/authentication/).
5. For Prism Central, check that its VM is on, and has enough disk space.

VMs keep running without Prism.

---

## A CVM's own disk is full

NCC warns when `/home` on a CVM is above 75%. For an AOS upgrade, it must be below 70%.

```bash
allssh "df -h /home"
```

Often it's old log bundles or upgrade files. Delete only what [KB-1540](https://portal.nutanix.com/kb/1540) names. Nutanix has a cleaning script there. Don't use it on Prism Central.

---

## NCC reports a problem

1. Read the message. It names a KB number.
2. Open `https://portal.nutanix.com/kb/<number>` and follow the steps.
3. Run only that check again. NCC prints its full name.
4. Common ones are in [Alerts and KB Articles](../known-issues/).

---

## Verify

The problem is solved when:

- [ ] `cluster status` shows every service **UP**
- [ ] Data Resiliency is **OK**
- [ ] `ncc health_checks run_all` has no new **FAIL**
- [ ] The alert is resolved, and doesn't come back
- [ ] Backups and replication run again

---

## See also

- [Nutanix — Diagnostics](../diagnostics/)
- [Nutanix — Escalation](../escalation/)
- [Nutanix — Procedures](../../operations/procedures/)
