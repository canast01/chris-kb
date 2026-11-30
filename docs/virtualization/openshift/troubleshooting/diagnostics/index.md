---
tags:
  - troubleshooting
search:
  boost: 1.5
description: "How to collect OpenShift logs, metrics, network traces and support data safely."
---
# OpenShift — Diagnostics

<div class="kb-summary">
How to collect OpenShift logs, metrics, network traces and support data safely.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

record_the_time_and_symptom: "Record the time and symptom" {shape: rectangle}
collect_read_only_data: "Collect read-only data" {shape: rectangle}
check_that_it_is_complete: "Check that it is complete" {shape: rectangle}
remove_private_data: "Remove private data" {shape: rectangle}
review_or_send_to_red_hat: "Review or send to Red Hat" {shape: rectangle}

record_the_time_and_symptom -> collect_read_only_data
collect_read_only_data -> check_that_it_is_complete
check_that_it_is_complete -> remove_private_data
remove_private_data -> review_or_send_to_red_hat
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

- **Privacy:** logs and captures can contain private data. Store them securely, and check
  them before you share them

---

## must-gather

This creates a temporary project and pod in the cluster, and may add some load. Check for
errors and make sure the collection finished.

```bash
oc adm must-gather --dest-dir=./must-gather
echo "Result: $?"
ls ./must-gather
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/gathering-cluster-data
```

Audit logs aren't included by default. They can be large and sensitive, so collect them
only if you need them:

```bash
oc adm must-gather -- /usr/bin/gather_audit_logs
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/gathering-cluster-data
```

For storage, networking or another product, use the image for **the version you have
installed**. Disconnected clusters need extra steps. See
[must-gather images](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/gathering-cluster-data). If must-gather can't run, use `oc adm inspect`.

## oc adm inspect (Targeted)

```bash
oc adm inspect clusteroperator/<name> --dest-dir=./inspect
oc adm inspect ns/<project> --dest-dir=./inspect
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

Check the files for private data. **Don't assume everything sensitive was removed.**

## Metrics-Based Diagnostics

```bash
oc adm top nodes
oc adm top pods -A
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/nodes/working-with-nodes
```

In the console, go to **Observe** to check alerts and metrics. Choose a time range that
covers the problem. These etcd queries use histogram buckets:

```text
histogram_quantile(0.99, rate(etcd_disk_wal_fsync_duration_seconds_bucket[5m]))
histogram_quantile(0.99, rate(etcd_network_peer_round_trip_time_seconds_bucket[5m]))
```

No data doesn't mean there's no problem.

## etcd Diagnostics

```bash
oc get etcd -o=jsonpath='{range .items[0].status.conditions[?(@.type=="EtcdMembersAvailable")]}{.status}{"\n"}{.message}{"\n"}{end}'
oc -n openshift-etcd get pods -l k8s-app=etcd -o wide
oc rsh -n openshift-etcd <etcd-pod> etcdctl endpoint status --cluster -w table
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/etcd/etcd-performance
```

The last command doesn't change etcd, but it opens a connection to an etcd container. Take
care, and don't run any other etcd commands there. Member database sizes can normally be
different. **Don't compact etcd, or defragment every member at once.** See
[etcd latency](../common-issues/index.md#etcd-high-latency).

## Network Diagnostics

Record the source and destination pods, nodes, ports and time. Test from the affected
app, and keep certificate checks on:

```bash
oc get pods -n <project> -o wide
oc get service,endpointslice,networkpolicy -n <project>
oc get pods -n openshift-ovn-kubernetes -o wide
oc get clusteroperators network
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

### Capture packets

Get approval first, because a capture can contain **passwords and private data**. This
example runs on one node for a short time. Change the filter to match your test:

```bash
oc adm must-gather --dest-dir ./captures --source-dir '/tmp/tcpdump/' --image registry.redhat.io/openshift4/network-tools-rhel8:latest --node-name <node> --host-network=true --timeout 30s -- tcpdump -i any -w /tmp/tcpdump/%Y-%m-%dT%H:%M:%S.pcap -W 1 -G 300 host <address>
ls -l ./captures
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/gathering-cluster-data
```

Make sure the capture files were copied before you use them. Delete them securely when
you no longer need them.

## Log Aggregation

```bash
oc get events -A --sort-by=.lastTimestamp
oc logs <pod> -n <project> -c <container> --since=1h
oc adm node-logs <node> -u kubelet
oc adm node-logs <node> -u crio
oc adm node-logs --role=master --path=kube-apiserver/
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

Events may be removed after a while, so save them early. If you use a logging system,
check its time range and whether logs are missing.

## Node-Level Diagnostics

A debug session gives you **root access to the node**. Only run read-only commands. Don't
change files, stop services or wipe storage here.

```bash
oc debug node/<node>

# Inside the debug session
chroot /host
systemctl is-active kubelet
systemctl is-active crio
df -h /var
exit
exit
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

If CRI-O isn't working, don't restart services or remove images as a quick fix. Red Hat's
CRI-O cleanup includes **draining the node, stopping services and wiping container
storage**. Get help from Red Hat Support before you use it.

## Verify resolution

- The original test works again, and the new logs don't show the same error
- The support files are complete, and you've checked them for private data
- You've removed debug sessions and any sensitive files you no longer need

---

## See also

- [OpenShift — Common Issues](../common-issues/)
- [OpenShift — Escalation](../escalation/)
