---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
---
# Cisco Nexus Dashboard — Troubleshooting Diagnostics

*Applies to: Cisco MDS / NX-OS*
![Cisco Nexus Dashboard — Troubleshooting Diagnostics](../../../../assets/san-cisco-nexus-dashboard-troubleshooting-diagnostics.svg)


Log in to a node as `rescue-user`, then run:

```bash
acs health
acs show cluster
acs show nodes
acs version
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

!!! danger "Don't reset a cluster that isn't healthy"
    `acs reboot clean` **erases all Nexus Dashboard data on the node**, and
    `acs reboot factory-reset` resets the node. Don't use either to fix an unhealthy
    cluster: you could permanently lose data. Contact Cisco TAC instead. On a
    single-node cluster, `acs reboot clean` can also break the cluster (CSCwt42224).

Log in to a node as `rescue-user`, then run:

```bash
acs health
acs show nodes
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

As `rescue-user`, you can use **read-only** `kubectl` commands. Pod names and namespaces can differ between versions, so list them first:

```bash
kubectl get pods -A
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

```bash
# Check etcd cluster health
ETCDCTL_API=3 etcdctl \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  endpoint health

# Check etcd leader
ETCDCTL_API=3 etcdctl \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  endpoint status --write-out=table

# Expected: one LEADER, two followers for a 3-node cluster
```

```text title="Expected output"
https://127.0.0.1:2379 is healthy: successfully committed proposal: took = 12.456ms

+------------------------+------------------+---------+---------+-----------+------------+-----------+------------+--------------------+--------+
|       ENDPOINT         |        ID        | VERSION | DB SIZE | IS LEADER | IS LEARNER | RAFT TERM | RAFT INDEX | RAFT APPLIED INDEX | ERRORS |
+------------------------+------------------+---------+---------+-----------+------------+-----------+------------+--------------------+--------+
| https://127.0.0.1:2379 | 8e4a7c2d9f1b5a3e |   3.5.9 | 45 MB   | true      | false      |    18     |   2847391  |      2847391       |        |
+------------------------+------------------+---------+---------+-----------+------------+-----------+------------+--------------------+--------+
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: context deadline exceeded` | Increase the timeout with `--command-timeout=10s` or verify etcd service is running with `systemctl status etcd`. |
    | `Error: x509: certificate signed by unknown authority` | Verify certificate paths are correct and CA certificate matches the etcd server's signing CA with `openssl verify -CAfile /etc/kubernetes/pki/etcd/ca.crt /etc/kubernetes/pki/etcd/server.crt`. |

From another computer on the management network, check that the port is open:

```bash
nc -zv <address> 443
```

```text title="Expected output"
Output varies. See: https://man7.org/linux/man-pages/man1/ncat.1.html
```

For checks on a node, see Cisco's [troubleshooting guide](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html).

As `rescue-user`, you can use **read-only** `kubectl` commands. Pod names and namespaces can differ between versions, so list them first:

```bash
kubectl get pods -A
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

Check the health of the database pods as `rescue-user`:

```bash
acs opensearch health
kubectl get pods -A
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

**Never delete indices to free up space.** You could permanently lose data. Don't change, restart or open containers, or edit databases. Cisco only documents **read-only** `kubectl` commands. Collect support data first (`acs techsupport collect`), then contact Cisco TAC. See the [troubleshooting guide](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html).

The old API examples here turned off certificate checks while sending a password, and some used addresses for the separate services in 3.x. **From 4.1.1, those services are part of one product.** Use the [API reference](https://developer.cisco.com/docs/nexus-dashboard/latest/) for your exact version. Keep certificate checks on, and treat a missing field as an error, not as zero.

From another computer on the management network, check that the port is open:

```bash
nc -zv <address> 443
```

```text title="Expected output"
Output varies. See: https://man7.org/linux/man-pages/man1/ncat.1.html
```

For checks on a node, see Cisco's [troubleshooting guide](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html).

Log in to a node as `rescue-user`, then run:

```bash
acs health
acs show cluster
acs show nodes
acs version
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

!!! danger "Don't reset a cluster that isn't healthy"
    `acs reboot clean` **erases all Nexus Dashboard data on the node**, and
    `acs reboot factory-reset` resets the node. Don't use either to fix an unhealthy
    cluster: you could permanently lose data. Contact Cisco TAC instead. On a
    single-node cluster, `acs reboot clean` can also break the cluster (CSCwt42224).

Don't change, restart or open containers, or edit databases. Cisco only documents **read-only** `kubectl` commands. Collect support data first (`acs techsupport collect`), then contact Cisco TAC. See the [troubleshooting guide](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html).


```d2
direction: down

symptom: Identify Symptom {shape: diamond}
verify_resolution: "Verify resolution" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> verify_resolution: investigate
verify_resolution -> resolution
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

---

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable

---

## See also

- [Nexus Dashboard — Common Issues](../common-issues/)
- [Nexus Dashboard — Escalation](../escalation/)
- [Nexus Dashboard — Health Checks](../../operations/health-checks/)
