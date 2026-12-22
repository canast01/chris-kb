---
tags:
  - nutanix
  - operations
  - cli
description: "Nutanix command reference: cluster, ncli, acli, ncc, logbay and allssh commands for daily work, checked against the official AOS command reference."
---
# Nutanix — CLI Reference

<div class="kb-summary">
The commands you'll use most, grouped by task. Every `ncli` and `acli` command here was checked against the official command reference for AOS 7.3.

*Applies to: AOS 7.x · AHV 10.x and 11.x*
</div>

---

## Before you begin

- Run these on a **CVM**, signed in as `nutanix` over SSH: `ssh nutanix@<cvm-ip>`
- Commands that only read are marked **safe**. Everything else changes something, so read [Procedures](../procedures/) first.
- Get help for any command: `ncli host help`, or press Tab in `acli`.

```d2
direction: right

ssh: "SSH to a CVM"
cl: "cluster\nservices"
nc: "ncli\ncluster, storage,\nusers, protection"
ac: "acli\nVMs, networks,\nAHV hosts"
ncc: "ncc and logbay\nhealth and logs"

ssh -> cl
ssh -> nc
ssh -> ac
ssh -> ncc
```

| Tool | For |
|---|---|
| `cluster` | Start, stop and check services |
| `ncli` | Cluster settings, storage, hosts, disks, alerts, users, protection |
| `acli` | VMs, networks, images and host maintenance on AHV |
| `ncc` | Health checks |
| `logbay` | Collect logs |
| `allssh`, `hostssh` | Run a command on all CVMs, or on all hosts |

---

## Cluster (safe)

```bash
# Services on every CVM. The second line shows only problems
cluster status
cluster status | grep -v UP

# Name, version, addresses
ncli cluster info
ncli cluster version

# How many failures can the cluster take, by type
ncli cluster get-domain-fault-tolerance-status type=node
ncli cluster get-domain-fault-tolerance-status type=disk
ncli cluster get-redundancy-state

# DNS and time servers
ncli cluster get-name-servers
ncli cluster get-ntp-servers
```

**Change settings:**

```bash
ncli cluster add-to-name-servers servers="<dns1>,<dns2>"
ncli cluster add-to-ntp-servers servers="<ntp1>,<ntp2>"
ncli cluster set-external-ip-address external-ip-address=<virtual-ip>
```

!!! danger "Commands that can stop everything"
    `cluster stop` stops storage for all VMs. The `destroy` command erases the cluster and **all its data**. It's never a way to fix a problem.

---

## Hosts and disks

```bash
# Safe
ncli host list
ncli disk list
ncli host get-remove-status
ncli disk get-remove-status
acli host.list
acli host.get <host-ip>
acli host.list_vms <host-ip>
```

```bash
# Can this host go into maintenance? This only checks
acli host.enter_maintenance_mode_check <host-ip>

# Move the VMs away, and back to normal
acli host.enter_maintenance_mode <host-ip> wait=true
acli host.exit_maintenance_mode <host-ip>
```

---

## Storage

```bash
# Safe
ncli storagepool list
ncli container list
ncli container list name=<container>
ncli vdisk list
ncli volume-group list
```

```bash
# Create a container. Compression is on by default
ncli container create name=<container> sp-name=<storage-pool>

# Turn on compression right away, for data written from now on
ncli container edit name=<container> enable-compression=true compression-delay=0

# Limit and reservation, in GiB
ncli container edit name=<container> adv-capacity=<GiB>
ncli container edit name=<container> res-capacity=<GiB>
```

---

## Virtual machines

```bash
# Safe
acli vm.list
acli vm.list power_state=off
acli vm.get <vm>
acli vm.disk_list <vm>
acli vm.nic_list <vm>
```

**Create a VM:**

```bash
acli vm.create <vm> num_vcpus=2 num_cores_per_vcpu=1 memory=8G uefi_boot=true
acli vm.disk_create <vm> create_size=100G container=<container> bus=scsi
acli vm.disk_create <vm> cdrom=true clone_from_image=<iso-image>
acli vm.nic_create <vm> network=<network>
acli vm.on <vm>
```

**Power, move, clone:**

```bash
acli vm.shutdown <vm>          # asks the operating system to shut down
acli vm.off <vm>               # like pulling the plug
acli vm.migrate <vm> host=<host-ip>
acli vm.clone <new-vm> clone_from_vm=<vm>
acli vm.update <vm> num_vcpus=4 memory=16G
```

**Keep VMs apart, or on certain hosts:**

```bash
acli vm_group.create <group>
acli vm_group.add_vms <group> vm_list=<vm1>,<vm2>
acli vm_group.antiaffinity_set <group>

acli vm.affinity_set <vm> host_list=<host-ip1>,<host-ip2>
```

**Snapshots:**

```bash
acli vm.snapshot_create <vm> snapshot_name_list=<snapshot>
acli vm.snapshot_list <vm>
acli vm.clone <new-vm> clone_from_snapshot=<snapshot>
acli snapshot.delete <snapshot>
```

---

## Networks and images

```bash
# Safe
acli net.list
acli net.get <network>
acli net.list_vms <network>
acli net.list_virtual_switch
acli net.list_host_nic <host-ip>
acli image.list
acli ha.get
```

```bash
# A network on VLAN 100
acli net.create <network> vlan=100

# Upload an image from a web server
acli image.create <image> source_url=<https://server/file.iso> container=<container> image_type=kIsoImage
acli image.create <image> source_url=<https://server/file.qcow2> container=<container> image_type=kDiskImage
```

---

## Alerts and events

```bash
ncli alerts list max-alerts=20
ncli events list max-events=20
ncli alerts history duration=7
```

Fix the cause before you resolve an alert:

```bash
ncli alerts resolve ids=<alert-id>
```

---

## Users and keys

```bash
ncli user list
ncli cluster list-public-keys
ncli cluster add-public-key name=<name> file-path=<file>
```

Create users in Prism, not with a command. A password in a command stays in the shell history.

---

## Protection domains

```bash
# Safe
ncli protection-domain list
ncli protection-domain list-snapshots name=<domain>
ncli protection-domain ls-schedules name=<domain>
ncli protection-domain list-replication-status
ncli remote-site list
```

See [Backup & Restore](../backup-restore/) for the commands that make changes.

---

## Health and logs

```bash
# All checks, or one
ncc health_checks run_all
ncc health_checks system_checks cluster_services_status

# The last result
less /home/nutanix/data/logs/ncc-output-latest.log

# Collect logs: the last 4 hours, or the last 2.5 hours
logbay collect
logbay collect --duration=-2h30m
```

---

## Run a command everywhere

```bash
allssh "df -h /home"
allssh "uptime"
hostssh "uptime"
```

!!! warning "Only use these for commands that read"
    `allssh` runs on **all** CVMs. A restart, stop or delete with `allssh` can take down the whole cluster at once.

---

## Services

```bash
# Services on this CVM, with their process IDs
genesis status

# Storage metadata ring: every CVM should show Up and Normal
nodetool -h 0 ring
```

Don't restart services by yourself to "see if it helps". Stopping the storage or metadata service on a second node can stop the cluster. Nutanix Support will tell you when a restart is safe.

---

## Sources

- [Command reference for AOS 7.3](https://portal.nutanix.com/page/documents/details?targetId=Command-Ref-AOS-v7_3)
- [Logbay](https://portal.nutanix.com/page/documents/details?targetId=NCC-Guide-NCC:ncc-ncc-logbay-cli-r.html)

## See also

- [Nutanix — Procedures](../procedures/)
- [Nutanix — Diagnostics](../../troubleshooting/diagnostics/)
