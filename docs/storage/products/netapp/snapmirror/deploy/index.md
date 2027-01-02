---
tags:
  - deployment
  - netapp
search:
  boost: 1.5
description: "How to peer two ONTAP clusters and create an async SnapMirror relationship."
---
# SnapMirror — Initial Configuration

<div class="kb-summary">
How to peer two ONTAP clusters and create an async SnapMirror relationship.

*Applies to: NetApp ONTAP 9 · SnapMirror*
</div>

```d2
direction: down

check_versions_network_and_licenses: "Check versions, network and licenses" {shape: rectangle}
create_intercluster_lifs: "Create intercluster LIFs" {shape: rectangle}
peer_clusters_and_check_encryption: "Peer clusters and check encryption" {shape: rectangle}
peer_the_svms: "Peer the SVMs" {shape: rectangle}
create_an_empty_dp_volume: "Create an empty DP volume" {shape: rectangle}
create_the_relationship_and_schedule: "Create the relationship and schedule" {shape: rectangle}
initialize_and_check_the_first_copy: "Initialize and check the first copy" {shape: rectangle}
check_a_scheduled_update: "Check a scheduled update" {shape: rectangle}

check_versions_network_and_licenses -> create_intercluster_lifs
create_intercluster_lifs -> peer_clusters_and_check_encryption
peer_clusters_and_check_encryption -> peer_the_svms
peer_the_svms -> create_an_empty_dp_volume
create_an_empty_dp_volume -> create_the_relationship_and_schedule
create_the_relationship_and_schedule -> initialize_and_check_the_first_copy
initialize_and_check_the_first_copy -> check_a_scheduled_update
```

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

These steps set up **async volume replication** on FAS, AFF and ASA systems. ASA r2 and
active sync use different steps.

## Prerequisites

- **Versions:** check both in NetApp's
  [version table](https://docs.netapp.com/us-en/ontap/data-protection/compatible-ontap-versions-snapmirror-concept.html).
  It works in both directions, so the destination doesn't have to be newer.
- **Old DP relationships:** convert them to XDP **before** you upgrade to ONTAP 9.12.1 or
  later ([NetApp's steps](https://docs.netapp.com/us-en/ontap/data-protection/convert-snapmirror-version-flexible-task.html)).
- **Network:** every node needs an intercluster interface (LIF). Every intercluster LIF
  must be able to reach every one on the other cluster. MTU settings must match. See
  [Ports](../architecture/ports/).
- **Licenses:** check NetApp's
  [license guide](https://docs.netapp.com/us-en/ontap/data-protection/snapmirror-licensing-concept.html).
- **Volume language:** it must be the same on the source and destination volumes.

## Configure Cluster Peering

Create the intercluster LIFs on **both** clusters, using each cluster's own names. First
follow NetApp's steps to choose the ports and create the failover group:

```bash
network interface create -vserver <cluster> -lif <lif-name> \
  -service-policy default-intercluster -home-node <node> -home-port <port> \
  -address <address> -netmask <netmask> -failover-group <group>
network interface show -service-policy default-intercluster
```

Official help: [NetApp, configure intercluster lifs use dedicated ports](https://docs.netapp.com/us-en/ontap/peering/configure-intercluster-lifs-use-dedicated-ports-task.html).

Create the peer relationship. Enter the passphrase only when ONTAP asks for it, and don't
save it in notes or scripts:

```bash
# Destination cluster: allow only the SVM you need, not *
cluster peer create -generate-passphrase -offer-expiration 2days \
  -peer-addrs <source-intercluster-LIFs> -initial-allowed-vserver-peers svm2

# Source cluster: enter the passphrase when asked
cluster peer create -peer-addrs <destination-intercluster-LIFs>
```

Official help: [NetApp, create cluster relationship 93 later](https://docs.netapp.com/us-en/ontap/peering/create-cluster-relationship-93-later-task.html).

```bash
# On both clusters
cluster peer show -instance
cluster peer health show
cluster peer show -fields auth-status-operational,encryption-protocol
```

Official help: [NetApp, cluster peer show](https://docs.netapp.com/us-en/ontap-cli/cluster-peer-show.html).

Check that the peer is available, healthy and using `tls-psk`. If it isn't encrypted, see
[Encryption](../security/encryption/).

## Configure SVM Peering

```bash
# Destination cluster
vserver peer permission show

# Source cluster
vserver peer create -vserver svm1 -peer-cluster <destination-cluster> \
  -peer-vserver svm2 -applications snapmirror
vserver peer show
```

Official help: [NetApp, create intercluster svm peer relationship 93 later](https://docs.netapp.com/us-en/ontap/peering/create-intercluster-svm-peer-relationship-93-later-task.html).

## Create First SnapMirror Relationship

`snapmirror create` **doesn't create the destination volume**. Follow NetApp's
[destination volume steps](https://docs.netapp.com/us-en/ontap/data-protection/create-destination-volume-task.html)
to create an empty DP volume that's at least as big as the source. Choose a
[policy](https://docs.netapp.com/us-en/ontap/data-protection/default-protection-policies-concept.html)
and a schedule. The policy chooses which snapshots are copied, and the schedule sets how
often updates run. Changing only the policy doesn't improve your RPO.

This example uses `MirrorAllSnapshots` and the built-in `hourly` schedule:

```bash
# Destination cluster
snapmirror create -source-path svm1:vol1 -destination-path svm2:vol1_dr \
  -type XDP -policy MirrorAllSnapshots -schedule hourly
snapmirror show -destination-path svm2:vol1_dr -fields state,status,policy,schedule
```

Official help: [NetApp, create replication relationship](https://docs.netapp.com/us-en/ontap/data-protection/create-replication-relationship-task.html).

## Initialize and Verify

The first copy can take a long time. **It doesn't restart by itself** after a node reboot
or takeover, so check it again afterwards and restart it if needed. Check that the destination volume is new and doesn't
contain data you need. Then start it:

```bash
# Destination cluster
snapmirror initialize -destination-path svm2:vol1_dr
snapmirror show -destination-path svm2:vol1_dr -fields state,status,healthy,lag-time,last-transfer-error
```

Official help: [NetApp, initialize replication relationship](https://docs.netapp.com/us-en/ontap/data-protection/initialize-replication-relationship-task.html).

## Test it

Wait for a scheduled update, then check its lag and history. To test failover without
breaking the relationship, use [Test failover](../operations/procedures/#test-failover).
**Don't break and resync the real relationship as a test.**

---

## Verify

- The state is `Snapmirrored`, `healthy` is `true`, and lag is within your RPO
- A **scheduled** update has succeeded, not only a manual one
- The [health check](../operations/scripts/) includes this relationship

---

## See also

- [Snapmirror — Procedures](../operations/procedures/)
- [Snapmirror — Common Issues](../troubleshooting/common-issues/)
- [Snapmirror — How It Works](../architecture/how-it-works/)
