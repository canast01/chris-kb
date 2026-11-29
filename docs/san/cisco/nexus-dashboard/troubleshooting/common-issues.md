---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
---
# Cisco Nexus Dashboard — Troubleshooting Common Issues

*Applies to: Cisco MDS / NX-OS*
![Cisco Nexus Dashboard — Troubleshooting Common Issues](../../../../assets/san-cisco-nexus-dashboard-troubleshooting-common-issues.svg)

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

Check the health of the database pods as `rescue-user`:

```bash
acs opensearch health
kubectl get pods -A
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

**Never delete indices to free up space.** You could permanently lose data. Don't change, restart or open containers, or edit databases. Cisco only documents **read-only** `kubectl` commands. Collect support data first (`acs techsupport collect`), then contact Cisco TAC. See the [troubleshooting guide](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html).

See [Backup and Restore](../../operations/backup-restore/). Check the backup history in the web interface, and test the backup storage under **Admin > System Settings**.

As `rescue-user`, you can use **read-only** `kubectl` commands. Pod names and namespaces can differ between versions, so list them first:

```bash
kubectl get pods -A
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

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
acs ntp show
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

Change NTP settings in the web interface. See [System Settings](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/working-with-system-settings.html).


```d2
direction: down

symptom: Identify Symptom {shape: diamond}
diagnostic_flow: "Diagnostic Flow" {shape: rectangle}
verify_resolution: "Verify resolution" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> diagnostic_flow: investigate
symptom -> verify_resolution: investigate
diagnostic_flow -> resolution
verify_resolution -> resolution
```

## Diagnostic Flow

```d2
direction: right

A: "A" {shape: rectangle}
A1: "acs health\nkubectl get pods -A\nCollect support data" {shape: rectangle}
A2: "Site and App Issues" {shape: rectangle}
B1: "B1" {shape: rectangle}
B2: "Check node NIC · NTP drift\nInvestigate quorum loss" {shape: rectangle}
B3: "Verify site credentials\nRe-register site in ND" {shape: rectangle}
B4: "Site and App Issues" {shape: rectangle}
C: "C" {shape: rectangle}
C1: "acs health\nkubectl get pods -A\nNever delete indices" {shape: rectangle}
C2: "Cluster Problems" {shape: rectangle}
D: "D" {shape: rectangle}
D1: "Renew ND TLS certificate\nVerify NTP synced\nacs ntp show" {shape: rectangle}
D2: "Cluster Problems" {shape: rectangle}
E: "E" {shape: rectangle}
E1: "Confirm site fabric connected\nCheck ND app version compatibility\nCollect support data, contact TAC" {shape: rectangle}
E2: "Site and App Issues" {shape: rectangle}
S: "What is the symptom?" {shape: rectangle}
B: "B" {shape: rectangle}

A -> A1
A1 -> A2
B1 -> B2
B1 -> B3
B3 -> B4
C -> C1
C1 -> C2
D -> D1
D1 -> D2
E -> E1
E1 -> E2
```

---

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

- [Nexus Dashboard — Diagnostics](../diagnostics/)
- [Nexus Dashboard — Escalation](../escalation/)
- [Nexus Dashboard — Health Checks](../../operations/health-checks/)
