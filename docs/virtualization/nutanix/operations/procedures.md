---
tags:
  - nutanix
  - operations
  - procedures
description: "Step-by-step Nutanix procedures: host maintenance, upgrades with LCM, adding and removing nodes, replacing a disk, cloning VMs, Guest Tools, and a full cluster shutdown."
---
# Nutanix — Procedures

<div class="kb-summary">
The common administrator tasks, with the checks to do before and after each one.

*Applies to: AOS 7.x · AHV 10.x and 11.x*
</div>

---

## Before you begin

Do these checks before **every** change on this page:

```bash
# All services must be UP on every CVM
cluster status

# Can the cluster lose a node right now? No line may show 0
ncli cluster get-domain-fault-tolerance-status type=node

# Full health check
ncc health_checks run_all
```

- In Prism Element, **Data Resiliency Status** must be **OK**.
- Work on **one node at a time**. Wait until the status is OK again before you start the next one.
- Make sure no upgrade, node removal or disk rebuild is running. Check **Tasks**.

---

## Put a host in maintenance mode

```d2
direction: right

a: "Resiliency OK?"
b: "Enter maintenance\nin Prism"
c: "VMs move away\nCVM shuts down"
d: "Do the work"
e: "Exit the\nsame way"
f: "Resiliency OK?"

a -> b: "yes"
b -> c -> d -> e -> f
```

!!! warning "Leave maintenance mode the same way you entered it"
    If you entered it in Prism, leave it in Prism. If you used commands, use commands. Mixing them can leave the node half in maintenance. Never use maintenance mode on a single-node cluster.

**Enter:**

1. In Prism Element, go to **Hardware → Table → Host** and select the host.
2. Choose **Enter Maintenance Mode**.
3. Choose **View these VMs** to see which VMs can't move. These are VMs with passthrough devices, host affinity or replication factor 1. Plan downtime for them.
4. Tick **Power-off VMs that can not migrate**, and confirm.
5. Wait for the tasks to finish. The CVM is now shut down. The host itself is still on.

**Exit:**

1. If you turned the host off, turn it on and wait until it has started.
2. Select the host and choose **Exit Maintenance Mode**.
3. Wait until the CVM is back, and Data Resiliency Status is **OK**.

??? note "With commands"
    This moves the VMs only. The CVM stays on.

    ```bash
    # Find the host's address, then check that everything can move
    acli host.list
    acli host.enter_maintenance_mode_check <host-ip>

    # Enter
    acli host.enter_maintenance_mode <host-ip> wait=true
    acli host.get <host-ip>

    # Exit
    acli host.exit_maintenance_mode <host-ip>
    ```

    In the output of `host.get`, `node_state` shows `EnteredMaintenanceMode` and `schedulable` shows `False`. After you exit, `schedulable` is `True` again.

    If you also need to stop the CVM, run this **on that CVM**, and only when the cluster can lose a node: `cvm_shutdown -P now`

---

## Upgrade with LCM

Life Cycle Manager (LCM) upgrades software and firmware, one node after the other.

**Before:**

- Check the upgrade path and the compatibility list on the Nutanix portal: Prism Central, AOS, AHV, backup product, hardware.
- Check that VMs can move. Hosts restart during AHV and firmware upgrades.
- Read the release notes.

**Order:**

1. **Prism Central first.** In its LCM: perform inventory, upgrade NCC, run the checks, then upgrade Prism Central.
2. **Then each cluster.** In LCM: perform inventory, then NCC, Foundation, AOS, AHV.
3. Perform inventory again, then upgrade firmware.
4. Run the NCC checks again.
5. Upgrade the services on top, such as Files or Objects.

**Steps in LCM:** open **LCM → Inventory → Perform Inventory**, then **Updates**. Select the updates, view the plan and start it. When the cluster has internet access, LCM puts the updates in the right order.

!!! danger "If an upgrade stops"
    Don't restart CVMs or hosts, and don't start it again and again. Read the message in LCM and [collect the logs](../../troubleshooting/diagnostics/). Open a support case if the cluster isn't healthy.

**Check:** the new versions show in LCM, NCC passes, Data Resiliency is OK, and a test VM can move between hosts.

---

## Add a node

1. Check compatibility between the new node and the cluster: model, hypervisor, disks.
2. Cable it, and set the address of its management port.
3. In Prism Element, go to **Hardware → + Expand Cluster**. Choose **Expand Cluster**, or **Prepare Now and Expand Later**.
4. Select the discovered node. If it isn't found, choose **Discover Hosts Manually**. Automatic discovery needs IPv6 multicast on the network.
5. Enter the host name and the addresses for the host, CVM and management port.
6. Run the checks, fix what fails, and start.

**Check:** the host shows in **Hardware → Table**, NCC passes, and the capacity has grown. Data spreads over the new node in the background.

---

## Remove a node

!!! danger "Check the space first"
    The other nodes must have room for the data of this node. You can't remove a node from a three-node cluster. While the removal runs, don't shut down its CVM and don't put it in maintenance mode.

1. Check that the cluster still has enough nodes for its [redundancy factor](../../architecture/design-standards/), and enough CPU, memory and storage.
2. Go to **Hardware → Table → Host**, select the host, and choose **Remove Host**.
3. Follow it in **Tasks**, or with a command:

```bash
ncli host get-remove-status
```

It can take hours or days, because all data on the node is copied first. Take the node out only after it's gone from the list and Data Resiliency is **OK**.

---

## Replace a failed disk

1. Check that Data Resiliency is **OK**. If it isn't, wait for the rebuild or call support.
2. Go to **Hardware → Diagram** and select the failed disk. **Write down its serial number and position.**
3. If it's still in the cluster, choose **Remove Disk** and wait for the task to finish.
4. Turn on the disk's light from Prism, or from the server's management page. Compare the serial number.
5. Replace it with a supported disk.
6. After a few minutes, the new disk joins by itself. If it shows **Unmounted Disk**, choose **Repartition and Add**. This erases the new disk, so make sure you've selected the right one.

**Check:** the disk shows in **Hardware → Table → Disk**, and NCC passes.

## Add disks

Insert the disks in empty slots, **one node at a time**, and wait at least two minutes before the next node. Adding disks to several nodes quickly can restart storage services on the whole cluster.

---

## Clone a VM

In Prism, select the VM and choose **Clone**. For a VM that you'll use as a template, first remove its identity: Sysprep on Windows, or `cloud-init clean` and a new machine ID on Linux.

```bash
acli vm.clone <new-vm> clone_from_vm=<source-vm>
```

---

## Take and restore a snapshot

```bash
acli vm.snapshot_create <vm> snapshot_name_list=<snapshot-name>
acli vm.snapshot_list <vm>
```

!!! danger "Restoring a snapshot replaces the VM's current data"
    To be safe, clone the snapshot to a new VM instead, and compare: `acli vm.clone <new-vm> clone_from_snapshot=<snapshot-name>`. Start the clone without a network, because it has the same name and address as the original.

Delete snapshots you don't need. A snapshot isn't a [backup](../backup-restore/). Never take a snapshot of a CVM.

---

## Move a VM

```bash
acli vm.migrate <vm> host=<target-host-ip>
```

Leave out `host=` to let the cluster choose.

---

## Install Nutanix Guest Tools

Guest Tools (NGT) adds application-consistent snapshots, file restore by the user, and drivers.

1. The VM must be on, and its container must not have replication factor 1.
2. In Prism Central, go to **Infrastructure → Compute → VMs**, select the VMs, then **Actions → Guest Tools → Set Up NGT**.
3. Choose **New NGT Installation**, then the options for snapshots (VSS) and Self Service Restore.
4. Let Prism install it with an administrator account, or install it yourself from the CD that Prism connects.

For the automatic installation, the cluster needs to reach the VM: port 5986 on Windows, 22 on Linux.

```bash
ncli nutanix-guest-tools list
```

---

## Change a container's limits

```bash
# See the settings
ncli container list name=<container>

# Most the container may use, in GiB
ncli container edit name=<container> adv-capacity=<GiB>
```

Changing the limit adds no space. Look at the free space of the whole storage pool first.

---

## Shut down the whole cluster

For a power cut or a move. All VMs stop.

1. Run NCC and fix problems. Data Resiliency must be **OK**.
2. **Write down** the addresses of all CVMs, hosts and management ports. You can't look them up in Prism later.
3. Pause backups and replication.
4. Shut down services such as Files, following their own guide.
5. Shut down all guest VMs from inside the operating system, and Prism Central last.
6. On one CVM, stop the cluster, and check that it's stopped:

    ```bash
    cluster stop
    cluster status
    ```

7. On **each** CVM: `sudo shutdown -P now`
8. Shut down each host from its management page with **Power Off Server - Orderly Shutdown**. From AHV 11.2, SSH to the hosts is limited by default, so use the management page or its remote console.

**Start again:**

1. Turn on the network, then all hosts. The CVMs start by themselves.
2. Wait until all CVMs answer, then on one CVM run `cluster start`.
3. Run `cluster status`. All services must be **UP**.
4. Wait until Data Resiliency is **OK**, then start Prism Central, domain controllers and DNS, databases, and applications.
5. Run NCC, and turn backups and replication on again.

!!! warning "DNS and time"
    If your DNS and time servers run on this cluster, start those VMs first. Better: keep one of each outside the cluster.

---

## Verify

After any change:

```bash
cluster status
ncli cluster get-domain-fault-tolerance-status type=node
ncc health_checks run_all
ncli alerts list
```

---

## Sources

- [Enter maintenance mode](https://portal.nutanix.com/page/documents/details?targetId=AHV-Admin-Guide:wc-node-maintenance-mode-enter-wc-t.html) and [exit](https://portal.nutanix.com/page/documents/details?targetId=AHV-Admin-Guide:wc-node-maintenance-mode-exit-wc-t.html)
- [Upgrade order](https://portal.nutanix.com/page/documents/details?targetId=Life-Cycle-Manager-Guide:top-upgrade-recommended-order-t.html)
- [Expand a cluster](https://portal.nutanix.com/page/documents/details?targetId=Web-Console-Guide-Prism-v7_6:wc-cluster-expand-wc-t.html) and [remove nodes](https://portal.nutanix.com/page/documents/details?targetId=Web-Console-Guide-Prism-v7_6:wc-removing-multiple-nodes-pc-t.html)
- [Add a disk](https://portal.nutanix.com/docs/Web-Console-Guide-Prism-v7_3:wc-adding-disk-wc-t.html) and [replace a disk](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA0VO000000CYYz0AO)
- [Shut down an AHV cluster](https://portal.nutanix.com/page/documents/details?targetId=AHV-Admin-Guide-v11_2:ahv-cluster-shut-down-t.html)
- [Set up Guest Tools](https://portal.nutanix.com/page/documents/details?targetId=Prism-Central-Guide:mul-ngt-pc-installation-t.html)

## See also

- [Nutanix — CLI Reference](../cli-reference/)
- [Nutanix — Health Checks](../health-checks/)
- [Nutanix — Common Issues](../../troubleshooting/common-issues/)
