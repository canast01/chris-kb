---
tags:
  - troubleshooting
search:
  boost: 1.5
description: "How to find the cause of common pod, node, etcd, DNS and operator problems safely."
---
# OpenShift — Common Issues

<div class="kb-summary">
How to find the cause of common pod, node, etcd, DNS and operator problems safely.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

check_the_cluster: "Check the cluster" {shape: rectangle}
read_events_and_logs: "Read events and logs" {shape: rectangle}
find_the_cause: "Find the cause" {shape: rectangle}
test_the_smallest_fix: "Test the smallest fix" {shape: rectangle}
check_the_app_again: "Check the app again" {shape: rectangle}

check_the_cluster -> read_events_and_logs
read_events_and_logs -> find_the_cause
find_the_cause -> test_the_smallest_fix
test_the_smallest_fix -> check_the_app_again
```

## Diagnostic Flow

Work from the symptom to the cause. Save events and logs before you restart anything. Don't
add access, delete data or force a change just to make the error go away.

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

```bash
oc whoami --show-server
oc get events -n <project> --sort-by=.lastTimestamp
oc describe pod <pod> -n <project>
oc get clusteroperators
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

## CrashLoopBackOff

```bash
oc logs <pod> -n <project> -c <container> --previous
oc get pod <pod> -n <project> -o yaml
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

Check the exit code, settings, probes, storage and dependencies. If the app needs a
different user ID, fix the image first. **Don't give it `anyuid` as a quick fix.** See
[SCCs](../../security/access-control/index.md#security-context-constraints-scc).

## ImagePullBackOff

Check the image name, registry access, DNS, certificate and pull secret. Keep TLS checks
on. Don't put passwords in commands or print the pull secret. If you need to change the
cluster's pull secret, keep every other login. See
[pull secret steps](../../operations/procedures/index.md#image-pull-secret-rotation).

## Pending Pods (Not Scheduling)

```bash
oc describe pod <pod> -n <project>
oc get nodes
oc get resourcequota,limitrange,pvc -n <project>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

Read the scheduler's events, then check capacity, node rules, taints, quotas and storage.
Add capacity or fix the rule that's blocking the pod. Don't delete other pods to make room.

## OOMKilled

```bash
oc describe pod <pod> -n <project>
oc adm top pods -n <project>
oc adm top nodes
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

Check for memory leaks and recent changes. Test a new memory limit, and make sure the node
has enough memory. If metrics are missing, check OpenShift's monitoring. **Don't install
another metrics server.**

## Node NotReady

```bash
oc describe node <node>
oc get events -A --field-selector involvedObject.name=<node>
oc adm node-logs <node> -u kubelet
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

`oc adm node-logs` might not work if the node can't be reached. Check its power, network,
disk, time and pending certificate requests. Don't approve every request or wipe CRI-O as
a quick fix. If its apps use shared storage, **make sure the old node is powered off**
before you replace them. If it's a control plane node, check etcd before you do anything else.

## etcd High Latency

First, check disk and network delays, other heavy workloads, and the etcd alerts. The
99th percentile should be less than **10 ms** for disk sync time and **50 ms** between
members.

!!! danger "Don't use the old etcd commands"
    **Don't compact etcd by hand or use `defrag --cluster`.** Both compaction and
    defragmentation are automatic. A member **stops responding** while it's being
    defragmented, so doing them all at once can take down the API.

If an alert says manual defragmentation is needed, back up etcd and make sure **every
member is healthy**. Then follow [Red Hat's steps](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/etcd/etcd-performance):

1. Find the leader, and leave it until **last**.
2. Defragment **one** member, then check its size and health.
3. Wait **at least one minute**, and until every member is healthy again.
4. Repeat for the next member, and finish with the leader.

If a member isn't healthy or something fails, stop and contact Red Hat Support. Don't use
a set database size as the only reason to defragment. `NOSPACE` alarms need to be cleared
only **after** you've fixed the space problem.

## DNS Failures

```bash
oc get clusteroperators dns
oc get pods -n openshift-dns -o wide
oc describe clusteroperator dns
oc get networkpolicy -n <project>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

Compare DNS from an affected app pod with DNS from a pod in another project. Check whether
a rule for outgoing traffic blocks DNS. Don't delete DNS pods before you save their logs.

## Cluster Operator Degraded

```bash
oc describe clusteroperator <name>
oc get clusteroperator <name> -o yaml
oc adm inspect clusteroperator/<name> --dest-dir=./inspect
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

Find and fix the cause shown in the conditions. **Don't edit an operator's status**, and
don't restart operators as a general fix. If it's unavailable, or you don't know the
cause, contact Red Hat Support.

## Verify resolution

- The original error is gone, and the app works for its users
- The [health check](../../operations/health-checks/index.md#run-this-routine) returns `0`
- You've removed any temporary access and files
- It's still working after you've watched it for long enough

---

## See also

- [OpenShift — Diagnostics](../diagnostics/)
- [OpenShift — Escalation](../escalation/)
- [OpenShift — Health Checks](../../operations/health-checks/)
