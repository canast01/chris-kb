---
tags:
  - learning-path
description: "A suggested order for learning OpenShift, from architecture to troubleshooting."
---
# Red Hat OpenShift Container Platform — Learning Path

<div class="kb-summary">
A suggested order for learning OpenShift, from architecture to troubleshooting.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: right

S1: "Architecture" {shape: rectangle}
S2: "Deploy" {shape: rectangle}
S3: "Operations" {shape: rectangle}
S4: "Security" {shape: rectangle}
S5: "Troubleshoot" {shape: rectangle}

S1 -> S2
S2 -> S3
S3 -> S4
S4 -> S5
```

## Stage 1 — Architecture

**Goal**: Understand how OCP components relate — from RHCOS nodes and the control plane to the network overlay and the Operator framework that manages everything.

**Read in this order**:

- [How It Works](../architecture/how-it-works/) — control plane internals (kube-apiserver, etcd, scheduler), how node settings change, and how pod traffic moves between nodes
- [Design Standards](../architecture/design-standards/) — cluster sizing decisions, tested limits, infrastructure nodes, etcd disks and networks
- [Integrations](../architecture/integrations/) — how to connect vSphere, sign-in, registries, GitOps and storage safely

**Why first**: The control plane and operator model are unlike traditional VM infrastructure. Without understanding CVO, cluster operators, and MachineConfig, every operational action feels arbitrary.

---

## Stage 2 — Deployment

**Goal**: Know the two install paths, the bootstrap process, and how to validate a fresh cluster before handing it to workload teams.

**Read**:

- [Deploy](../deploy/) — install methods, DNS, protecting the install files, and the final checks
- [Install & Upgrade](../operations/install-upgrade/) — channels, update risks and checks, and what to do if an update fails

**Why second**: IPI automation hides many steps that break silently on UPI. Understanding the bootstrap sequence prevents install failures from becoming multi-hour mysteries.

---

## Stage 3 — Operations

**Goal**: Run day-to-day cluster operations confidently — health checks, CLI fluency, patching nodes, and protecting etcd.

**Read in this order**:

- [Health Checks](../operations/health-checks/) — a read-only check that reports UNKNOWN if it can't get the data
- [CLI Reference](../operations/cli-reference/) — common commands, with the ones that change the cluster marked
- [Procedures](../operations/procedures/) — safe node maintenance, scaling, certificate requests and pull secrets
- [Backup & Restore](../operations/backup-restore/) — etcd backups, choosing a Red Hat recovery guide, and app backups
- [Scripts](../operations/scripts/) — the tested, read-only health check script

**Why third**: Operators need CLI and health-check fluency before touching node configuration. A machine config change can reboot every node in a pool.

---

## Stage 4 — Security

**Goal**: Lock down cluster access using RBAC and SCCs, enforce authentication, and understand what encryption protects at rest and in transit.

**Read**:

- [Access Control](../security/access-control/) — ClusterRole/Role bindings, service account scoping, and least-privilege project isolation
- [Authentication](../security/authentication/) — adding sign-in providers, token lifetimes and safely removing `kubeadmin`
- [Encryption](../security/encryption/) — etcd encryption at rest, certificates, private CAs and image signatures
- [Hardening](../security/hardening/) — workload and network security, compliance scans and audit logs

**Why fourth**: Security context constraints are OCP-specific and enforced at admission time — pods may not start if they don't meet the SCC rules. Understand RBAC first so SCC assignments make sense.

---

## Stage 5 — Troubleshooting

**Goal**: Diagnose cluster-level failures systematically using must-gather, operator logs, and event streams before escalating to Red Hat.

**Read**:

- [Common Issues](../troubleshooting/common-issues/) — pod, node, etcd, DNS and operator problems
- [Diagnostics](../troubleshooting/diagnostics/) — must-gather, `oc adm inspect`, metrics, logs and packet captures
- [Escalation](../troubleshooting/escalation/) — what to collect, what not to send, and when to contact Red Hat

**Why last**: Troubleshooting makes most sense once you know the normal operating state and can recognise deviations in operator status, node conditions, and network flows.

---

## See also

- [OpenShift — Deploy](../deploy/)
- [OpenShift — Procedures](../operations/procedures/)
- [OpenShift — Common Issues](../troubleshooting/common-issues/)
