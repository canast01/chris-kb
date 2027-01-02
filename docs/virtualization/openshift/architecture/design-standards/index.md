---
tags:
  - architecture
description: "How to plan OpenShift node sizes, etcd disks, networks, storage and machine sets."
---
# OpenShift — Design Standards

<div class="kb-summary">
How to plan OpenShift node sizes, etcd disks, networks, storage and machine sets.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

list_what_your_apps_need: "List what your apps need" {shape: rectangle}
choose_the_number_of_nodes: "Choose the number of nodes" {shape: rectangle}
plan_network_and_storage: "Plan network and storage" {shape: rectangle}
test_under_load: "Test under load" {shape: rectangle}
leave_room_for_failures: "Leave room for failures" {shape: rectangle}

list_what_your_apps_need -> choose_the_number_of_nodes
choose_the_number_of_nodes -> plan_network_and_storage
plan_network_and_storage -> test_under_load
test_under_load -> leave_room_for_failures
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

## Cluster Sizing Tiers

| Cluster | Control plane | Compute |
|---|---|---|
| Three-node | 3. They also run apps | 0 |
| Standard | 3 | At least 2 |

Red Hat doesn't give exact sizes for every cluster. Test with your own apps, and leave
enough room to lose a node or update one. Three-node clusters can need extra subscriptions.

## Node Sizing Reference

These control plane sizes come from Red Hat's **AWS tests**. Use them as a starting point,
not a limit or guarantee:

| Compute nodes | CPU cores | Memory |
|---|---|---|
| 24 | 4 | 16 GB |
| 120 | 8 | 32 GB |
| 252, with OVN-Kubernetes | 24 | 128 GB |

Red Hat has **tested up to 2,000 nodes**, but that isn't a hard limit. The default is
250 pods for each node. Red Hat has tested 500 with a custom setting. See
[sizing](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/scalability_and_performance/recommended-performance-and-scalability-practices) and
[tested limits](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/scalability_and_performance/planning-your-environment-according-to-object-maximums).

## Infrastructure Nodes

You can move the router, registry, monitoring and logging to these nodes. They need the
right labels, taints and tolerations. Before you add a taint, check that **every** pod
that needs to run there can tolerate it. Check the subscription rules too, because other
workloads can change what counts. See
[infrastructure nodes](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/machine_management/creating-infrastructure-machinesets).

## etcd Disk Sizing and Validation

| Cluster | Sequential writes |
|---|---|
| Minimum | 50 IOPS of 8 KB, including `fdatasync`, in less than **10 ms** |
| Heavily loaded | 500 IOPS of 8,000 bytes (2 ms) |

The 99th percentile should be less than **10 ms** for disk sync time, and less than
**50 ms** for the time between members. Use dedicated, low-latency SSD or NVMe drives.
Avoid spinning disks, NFS, iSCSI, NAS and SAN storage for etcd.

Red Hat's test **writes data to the etcd disk**. Run it before installation, or plan it
with Red Hat's guidance. See [etcd practices](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/etcd/etcd-practices).

## Network CIDR Planning

Make sure the pod, service and node networks don't overlap with each other, or with any
network the cluster needs to reach.

| Network | After installation |
|---|---|
| Pods (`clusterNetwork`) | You can **expand** it with OVN-Kubernetes, but this doesn't change `hostPrefix`. If the cluster uses a proxy, it **reboots every node** |
| Services (`serviceNetwork`) | You **can't expand** it. Choose a large enough range |

Set the cluster MTU **100 bytes below the lowest node MTU** for OVN-Kubernetes. For
example, use 1400 if the lowest is 1500. The installer normally sets it for you. Changing
it later needs **at least two rolling reboots**. See
[network ranges](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/configuring_network_settings/configuring-cluster-network-range) and
[MTU changes](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/advanced_networking/changing-cluster-network-mtu).

## StorageClass Standards

Choose a storage class by access mode, performance, snapshots, expansion and recovery
needs. Its name doesn't tell you those things. `reclaimPolicy: Delete` can **delete the
storage when you delete the claim**.

```bash
oc get storageclass
oc describe storageclass <name>
oc get pvc -A
```

Official help: [Red Hat, using container storage interface csi](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/storage/using-container-storage-interface-csi).

Test storage in a test project, then delete **only** that test claim. Don't use `default`
for tests.

## MachineSet Design

A machine set needs the full settings for your platform, including its image, network,
storage and accounts. Use Red Hat's platform example, start small, and watch each machine.
For vSphere, start with
[the machine set examples](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/machine_management/creating-infrastructure-machinesets).

Changes to a machine set affect **new machines only**. To scale automatically, set up both
autoscaler types and test their limits. See
[autoscaling](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/machine_management/applying-autoscaling).

---

## See also

- [OpenShift — How It Works](../how-it-works/)
- [OpenShift — Deploy](../../deploy/)
