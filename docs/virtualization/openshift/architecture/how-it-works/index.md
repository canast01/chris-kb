---
tags:
  - architecture
description: "How the OpenShift control plane, etcd, Operators, node updates and network fit together."
---
# OpenShift — How It Works

<div class="kb-summary">
How the OpenShift control plane, etcd, Operators, node updates and network fit together.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

user_or_app: "User or app" {shape: rectangle}
api_server_checks_access: "API server checks access" {shape: rectangle}
etcd_stores_the_state: "etcd stores the state" {shape: rectangle}
controllers_and_scheduler_act: "Controllers and scheduler act" {shape: rectangle}
kubelet_runs_pods_with_cri_o: "kubelet runs pods with CRI-O" {shape: rectangle}

user_or_app -> api_server_checks_access
api_server_checks_access -> etcd_stores_the_state
etcd_stores_the_state -> controllers_and_scheduler_act
controllers_and_scheduler_act -> kubelet_runs_pods_with_cri_o
```

## Control Plane Components

| Component | What it does |
|---|---|
| API server | Checks requests and provides the API |
| etcd | Stores the cluster's state |
| Scheduler | Chooses nodes for new pods |
| Controllers | Work to match the required state |
| Cluster Version Operator | Manages the OpenShift version and its operators |
| kubelet and CRI-O | Run containers on each node |

```bash
oc get clusteroperators
oc get pods -n openshift-kube-apiserver
oc get pods -n openshift-etcd
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/architecture/control-plane
```

## etcd Quorum Rules

More than half of the members must be available for etcd to make changes.

| Members | Needed for quorum | Can lose |
|---|---|---|
| 3 | 2 | 1 |
| 5 | 3 | 2 |

Losing quorum isn't the same as losing one member, so the recovery steps are different.
See [backup and recovery](../../operations/backup-restore/index.md#etcd-restore-procedure-full-dr-quorum-lost).

### etcd Operational Maintenance

- Compaction runs automatically **every 5 minutes**. Don't run it by hand
- The etcd Operator defragments members **automatically**. Only do it yourself if an
  alert and Red Hat's guide say it's needed. See
  [etcd latency](../../troubleshooting/common-issues/index.md#etcd-high-latency)
- Back up with `cluster-backup.sh`. A snapshot on its own leaves out the static pod
  resources you need for a restore

## Operator Pattern

An operator compares the current state with the required state, then works to close the gap.

### ClusterOperator Conditions

| Condition | Meaning |
|---|---|
| `Available=False` | Part of the operator isn't working. Needs action |
| `Progressing=True` | A change is rolling out |
| `Degraded=True` | It hasn't matched its required state for a while. **This doesn't always mean there's an outage** |
| `Upgradeable=False` | Minor updates are blocked |

## MachineConfig and MCO

The Machine Config Operator manages node settings. For most changes, it **cordons,
drains, updates and reboots** each node, then lets pods run on it again. Some changes need
fewer steps. A custom pool also gets the worker pool's settings, and can update **at the
same time** as other pools. See
[Machine Config Operator](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/machine_configuration/machine-config-index).

Draining a node doesn't make it reapply its settings. If a pool is degraded, find out why
before you change or drain anything:

```bash
oc get mcp
oc describe mcp <pool>
oc get nodes
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/machine_configuration/machine-config-index
```

## Networking — OVN-Kubernetes Internals

OVN-Kubernetes uses **Geneve on UDP 6081** between nodes. Its settings add 100 bytes to
each packet. From 4.17, clusters can't use the old OpenShift SDN plugin, so they must
move to OVN-Kubernetes **before updating to 4.17**. Pod and container names can change
between versions, so list them instead of copying an old name:

```bash
oc get pods -n openshift-ovn-kubernetes -o wide
oc get network.config cluster -o yaml
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

Don't change OVN databases or network flows by hand.

## Node Types

| Type | Use |
|---|---|
| Control plane | Runs the API and etcd. Usually doesn't run apps, except on clusters such as three-node |
| Compute (worker) | Runs apps |
| Infrastructure | Runs supported OpenShift services, such as routers and monitoring |

Custom control plane pools **aren't supported**. A worker node can belong to only one
custom pool. See
[infrastructure nodes](../design-standards/index.md#infrastructure-nodes).

---

## See also

- [OpenShift — Design Standards](../design-standards/)
- [OpenShift — Deploy](../../deploy/)
- [OpenShift — Integrations](../integrations/)
