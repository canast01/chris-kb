---
tags:
  - operations
description: "Read-only checks for operators, nodes, machine config pools, etcd and certificate requests."
---
# OpenShift — Health Checks

<div class="kb-summary">
Read-only checks for operators, nodes, machine config pools, etcd and certificate requests.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

check_which_cluster_it_is: "Check which cluster it is" {shape: rectangle}
run_the_read_only_script: "Run the read-only script" {shape: rectangle}
review_every_problem: "Review every PROBLEM" {shape: rectangle}
never_treat_unknown_as_healthy: "Never treat UNKNOWN as healthy" {shape: rectangle}
check_alerts_and_apps: "Check alerts and apps" {shape: rectangle}

check_which_cluster_it_is -> run_the_read_only_script
run_the_read_only_script -> review_every_problem
review_every_problem -> never_treat_unknown_as_healthy
never_treat_unknown_as_healthy -> check_alerts_and_apps
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

## Health Check Triage Flow

| Result | What to do |
|---|---|
| `0` (OK) | These checks passed. Still check alerts, storage, networking and your apps |
| `2` (PROBLEM) | Look into each problem. Check any `UNKNOWN` lines too |
| `3` (UNKNOWN) | **Don't treat this as healthy.** Fix your access or the missing data, then run it again |

## Run This Routine

Save [openshift_health.py](../scripts/index.md#openshift_healthpy) first. Run it with the
number of nodes your cluster **should** have, not just however many are listed now:

```bash
python3 openshift_health.py --expect-nodes 3
echo "Result: $?"
```

```text title="Example output (test data)"
Cluster: https://api.test.example.com:6443
Read: 2 operators, 3 nodes, 2 pools, 1 CSRs
PROBLEM: operator storage: Degraded=True
PROBLEM: CSR csr-1: pending, from system:node:w9. Review it before you approve it
RESULT: PROBLEM
Result: 2
```

In this example, the **degraded** storage operator and the pending certificate request are
both problems. The script needs read access to nodes, certificate requests and cluster
settings. It doesn't support hosted control planes.

## Cluster Operator Health

```bash
oc get clusterversion
oc get clusteroperators
oc describe clusteroperator <name>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/updating_clusters/understanding-openshift-updates-1
```

| Condition | What it means |
|---|---|
| `Available=False` | Part of the operator isn't working. **Needs action** |
| `Degraded=True` | It hasn't matched its required state for a while. Look into it, but **this alone doesn't mean there's an outage** |
| `Progressing=True` | A change is rolling out. This is normal during planned work |
| `Upgradeable=False` | **Minor updates** are blocked, but patch updates usually aren't |

Go by the **column names**, not their positions. No matching rows doesn't mean the cluster
is healthy, because the command may have failed.

## Node Health

```bash
oc get nodes -o wide
oc describe node <node>
oc adm top nodes
oc get mcp -o custom-columns='NAME:.metadata.name,UPDATED:.status.conditions[?(@.type=="Updated")].status,UPDATING:.status.conditions[?(@.type=="Updating")].status,DEGRADED:.status.conditions[?(@.type=="Degraded")].status,PAUSED:.spec.paused'
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/nodes/working-with-nodes
```

Check that every expected node is listed and `Ready`, with no memory, disk or process ID
pressure. Every pool should be updated, not updating, not degraded and not paused.

## etcd Health

```bash
oc get clusteroperators etcd
oc get etcd -o=jsonpath='{range .items[0].status.conditions[?(@.type=="EtcdMembersAvailable")]}{.status}{"\n"}{.message}{"\n"}{end}'
oc -n openshift-etcd get pods -l k8s-app=etcd -o wide
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/etcd/backing-up-and-restoring-etcd-data
```

Make sure every expected control plane node has a healthy member. Don't remove a member or
delete its pod to clear an error.

## Networking Health

```bash
oc get clusteroperators network dns ingress
oc get pods -n openshift-ovn-kubernetes -o wide
oc get pods -n openshift-dns -o wide
oc get pods -n openshift-ingress -o wide
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

Also test DNS, a service and a route **from a real app's network**. Keep certificate checks
on. Pods that are running don't prove that traffic is getting through.

## Storage Health

```bash
oc get clusteroperators storage
oc get storageclass
oc get pvc -A
oc get volumeattachments
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/storage/using-container-storage-interface-csi
```

Look into claims that stay `Pending` or are `Lost`. A claim can stay `Pending` until a pod
needs it, if its storage class waits for a pod first. A `Bound` claim doesn't prove that
the app can read or write its data.

## etcd Performance Check

Use the console's metrics, over a useful time range:

| What to check | Target |
|---|---|
| 99th percentile disk sync time | Less than **10 ms** |
| 99th percentile time between members | Less than **50 ms** |
| Leader changes | Look into repeated or unexpected changes |

Don't run an etcd performance test on a busy production cluster, because it adds load.
Red Hat's disk test also **writes test data**, so plan when to run it. See
[etcd practices](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/etcd/etcd-practices).

Compaction and defragmentation are **automatic**. Don't compact etcd by hand or defragment
every member at once. See
[etcd defragmentation](../../troubleshooting/common-issues/index.md#etcd-high-latency).

## Node Resource Check

```bash
oc adm top nodes
oc adm top pods -A
oc describe node <node>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/nodes/working-with-nodes
```

If metrics are missing, check OpenShift's monitoring. Don't install another metrics
server. Don't delete images by hand to free up disk space. Find out what's using it, and
let OpenShift clean up images.

## Verify

- The address shown is for the right cluster, and the node count is correct
- The script returned `0`
- There are no unreviewed critical alerts, and your app tests pass
- You've looked into or escalated every `PROBLEM` and `UNKNOWN`

---

## See also

- [OpenShift — Common Issues](../../troubleshooting/common-issues/)
- [OpenShift — Procedures](../procedures/)
- [OpenShift — CLI Reference](../cli-reference/)
