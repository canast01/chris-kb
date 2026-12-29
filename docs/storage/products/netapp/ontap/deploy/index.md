---
tags:
  - deployment
  - netapp
search:
  boost: 1.5
description: "Build a new ONTAP cluster: plan, cable, create the cluster, add nodes, then set up licenses, time, support messages, network and disks."
---
# ONTAP — Deploy

<div class="kb-summary">
Build a new ONTAP cluster: plan, connect the cables, create the cluster, add the nodes, then set up the basics and check everything.

*Applies to: ONTAP 9.18.1–9.20.1 on FAS and AFF, and ASA (not ASA r2)*
</div>

```d2
direction: down
plan: "1. Plan: addresses, names, versions"
cable: "2. Rack, connect cables, power on ALL nodes"
create: "3. Create the cluster on the first node"
join: "4. Join the other nodes, one at a time"
base: "5. Licenses, time, support messages"
net: "6. Network"
disk: "7. Disks and local tiers"
check: "8. Check, and test a failover" {shape: hexagon}
plan -> cable -> create -> join -> base -> net -> disk -> check
```

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** the names and addresses are examples. Replace them, and check the cluster name in the prompt before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's guides, but **weren't run on a real cluster**

ASA r2 systems (A20, A30, A50, A70, A90, A1K, C30) use [these steps](https://docs.netapp.com/us-en/asa-r2/install-setup/initialize-ontap-cluster.html), and AFX systems use [these](https://docs.netapp.com/us-en/ontap-afx/install-setup/cluster-setup.html).

## Step 1: Plan

Fill in NetApp's [setup worksheet](https://docs.netapp.com/us-en/ontap/software_setup/gather_cluster_setup_information.html) first. You need:

- A cluster name and an `admin` password, kept in your password store
- One **cluster management** address, and one **node management** address per node
- One address per node for the **SP or BMC**. This lets you reach a node when ONTAP doesn't run
- DNS servers, time (NTP) servers and a mail server
- License files from the [NetApp Support Site](https://mysupport.netapp.com/)

Check that your servers, cards, switches and ONTAP version work together in the [Interoperability Matrix](https://imt.netapp.com/matrix/), and check limits in the [Hardware Universe](https://hwu.netapp.com/).

## Step 2: Rack, connect and power on

Follow the guide for **your exact model** in [ONTAP hardware systems](https://docs.netapp.com/us-en/ontap-systems/). Cables, shelf limits and the order to switch things on are different for each model.

- Connect each node to **two** power circuits
- Connect each disk shelf by two separate paths
- **Switch on all the nodes** before you start the setup. ONTAP needs this to find them

## Step 3: Create the cluster

NetApp recommends **System Manager** for this:

1. Connect a laptop to the console port of the first node. The setup wizard starts.
2. Type `yes` to accept the AutoSupport message, then give the node its management address.
3. Open `https://` and that address in a browser. **System Manager finds the other nodes.**
4. Enter the cluster name, the `admin` password, the cluster management address, DNS and NTP.
5. Select **Submit**.

If you use the console instead, answer `create` when the wizard asks whether to create or join a cluster. Keep the suggested settings for the private cluster network unless your network team says otherwise.

## Step 4: Join the other nodes

System Manager can add all the nodes in step 3. On the console, do **one node at a time**: start the wizard on the next node and answer `join`. If it asks for a **cluster interface** address, that's an address on the **private cluster network** of a node that's already in the cluster. It isn't the cluster management address.

```bash
cluster show
storage failover show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/software_setup/setup-cluster.html
```

Every node must show `true` for health and eligibility. For each pair, takeover must be possible, and the state must be `Connected to` the other node.

## Step 5: Set up the basics

### Licenses

From ONTAP 9.10.1, licenses come as **files**. Add them in System Manager: **Cluster > Settings > Licenses**. The 28-character keys are for older versions.

```bash
system license show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/system-admin/install-license-task.html
```

### Time

Use at least three time servers. If clocks are wrong, Windows sign-in (Kerberos) fails, and logs are hard to compare.

```bash
cluster time-service ntp server create -server ntp1.example.com
cluster time-service ntp server create -server ntp2.example.com
cluster time-service ntp server create -server ntp3.example.com
cluster date modify -timezone Etc/UTC
cluster date show
set -privilege advanced
cluster time-service ntp status show
set -privilege admin
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/cluster-time-service-ntp-status-show.html
```

Each node must reach the servers, and one of them must be `Currently Selected Server`.

### Support messages (AutoSupport)

AutoSupport tells NetApp about faults. **Use HTTPS.** Mail can't send large files, and it isn't encrypted by default.

```bash
system node autosupport modify -node * -state enable -support enable -transport https
system node autosupport invoke -node * -type test -message "New cluster test"
system node autosupport history show
system node autosupport check show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/system-admin/requirements-autosupport-reference.html
```

If you use a proxy, add `-proxy-url`. The history must show that the test was sent. Then find the cluster in [Digital Advisor](https://docs.netapp.com/us-en/active-iq/).

## Step 6: Set up the network

```bash
network port show
network port broadcast-domain show
network interface show
network interface show -is-home false
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/network-interface-show.html
```

- A **broadcast domain** is a group of ports on the same network. Check that every port is in the right one: ONTAP moves addresses only between ports that can reach each other
- The MTU must be the same on ONTAP, the switches and the servers
- Every address must be `up` and on its home port
- Use **service policies** for new addresses, such as `default-data-files`. The `role` and `firewall policy` options in old guides are out of date

Check the private cluster network too. This is an advanced command that only sends test messages:

```bash
set -privilege advanced
cluster ping-cluster -node node1
set -privilege admin
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/cluster-ping-cluster.html
```

## Step 7: Set up the disks

A **local tier** (also called an aggregate) is a group of disks with RAID protection. Volumes live in it.

| RAID type | Disks that can fail in one group | Default for |
|---|---|---|
| RAID-DP | 2 | SSDs and fast hard disks |
| RAID-TEC | 3 | Large hard disks (6 TB and bigger) |

System Manager suggests a layout: **Storage > Tiers**. With commands, **look first, then create**:

```bash
storage disk show -container-type unassigned
storage aggregate show-spare-disks
storage aggregate create -aggregate aggr1_node1 -node node1 -diskcount 12 -simulate true
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/storage-aggregate-create.html
```

`-simulate true` only shows the plan. If the plan is right, run the command again without it. Do the same for the other node.

- **Keep spare disks.** ONTAP uses a spare straight away when a disk fails
- **You can't take disks out of a local tier later**, so don't use them all at once
- Don't assign disks by hand unless your model's guide says so

## Step 8: Check everything

```bash
system health status show
system health alert show
storage failover show
storage disk show -broken
storage aggregate show -fields state,raidstatus,percent-used
network interface show -status-oper down
event log show -severity ERROR -time >1d
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/system-health-status-show.html
```

Run NetApp's [Active IQ Config Advisor](https://docs.netapp.com/us-en/ontap/software_setup/task_check_cluster_with_config_advisor.html). It finds wrong cables and settings.

**Before you put real data on it,** test a planned takeover and giveback with NetApp's [steps](https://docs.netapp.com/us-en/ontap/high-availability/ha_manual_takeover.html). Work must continue on the other node.

## If something fails

| What you see | Check |
|---|---|
| The setup doesn't find a node | It's switched on, and its cluster cables are right |
| A node with ONTAP 9.17.1 or later can't join a 9.16.1 cluster | A [known issue](https://kb.netapp.com/on-prem/ontap/DP/SnapMirror/SnapMirror-Issues/CONTAP-635436) with 9.16.1P10 and later. Contact NetApp Support |
| Takeover isn't possible | The reason in `storage failover show`. Fix it before you go live |
| AutoSupport isn't sent | DNS, the proxy, and TCP 443 to the internet |
| Disks are missing | Shelf cables and power. **Don't move disks around** |

!!! danger "Old disk write test"
    An old version of this page had a write test for a server's disk. It could overwrite live data. See [Getting Started](../../deploy/index.md#step-4-make-an-iscsi-disk) for what to do.

## Verify

- Step 8 shows no faults, and the takeover test passed
- NetApp received the test message
- [Hardening](../security/hardening.md) is done, and a second person can sign in
- The [health check](../operations/health-checks.md) runs every day

## See also

- [NetApp ONTAP — Getting Started](../../deploy/index.md) — make your first storage
- [ONTAP — Design Standards](../architecture/design-standards.md)
- [ONTAP — Install & Upgrade](../operations/install-upgrade.md)
