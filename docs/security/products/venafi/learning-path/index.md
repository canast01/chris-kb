---
tags:
  - learning-path
  - security
description: "Recommended reading order for Venafi machine identity management. Follow these stages in order to build a complete mental model before working with it in..."
---
# Venafi — Learning Path

<div class="kb-summary">
Recommended reading order for Venafi machine identity management. Follow these stages in order to build a complete mental model before working with it in production.

*Applies to: Venafi TLS Protect*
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

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Stage 1 — Architecture

**Goal**: Understand how Venafi TLS Protect discovers, classifies, and enforces certificate policy across the enterprise, and how it integrates with CAs and downstream consumers.

**Read in this order**:

- [How It Works](../architecture/how-it-works/) — The servers, the database, policy folders, and the way of a certificate from request to renewal
- [Design Standards](../architecture/design-standards/) — A simple standard: folders, names, key types, how long certificates last, and when to renew
- [Integrations](../architecture/integrations/) — Certificate authorities, Kubernetes, HashiCorp Vault, Terraform, ServiceNow and syslog

**Why first**: Venafi's policy tree determines which CA issues which certificate type and who can approve requests — understanding this model before deployment prevents certificate issuance policy gaps.

---

## Stage 2 — Deployment

**Goal**: Install Venafi TPP, configure CA connectors, build the policy tree, and run initial certificate discovery.

**Read**:

- [Install & Upgrade](../operations/install-upgrade/) — Supported versions, what a server needs, how to install and upgrade, and what can break

---

## Stage 3 — Operations

**Goal**: Run discovery, manage certificate requests and renewals, enforce policy violations, and report on machine identity inventory.

**Read in this order**:

- [Health Checks](../operations/health-checks/) — What to check each day, week and month
- [CLI Reference](../operations/cli-reference/) — Request, renew and revoke certificates with `vcert`, and check the servers with the API
- [Procedures](../operations/procedures/) — Request, renew, install and revoke a certificate, scan the network, and add a CA
- [Backup & Restore](../operations/backup-restore/) — Back up the database **and the encryption key**, and restore them
- [Scripts](../operations/scripts/) — A read-only report of certificates that end soon

---

## Stage 4 — Security

**Goal**: Enforce certificate policy, protect Venafi's own credentials, and ensure only authorised users can request or approve certificates.

**Read**:

- [Access Control](../security/access-control/) — System roles, permissions on folders, approvals and reviews
- [Authentication](../security/authentication/) — Sign-in with MFA, tokens for programs, and the emergency account
- [Encryption](../security/encryption/) — The software key and the HSM, private keys, and TLS versions
- [Hardening](../security/hardening/) — A checklist to protect the servers

---

## Stage 5 — Troubleshooting

**Goal**: Diagnose failed certificate requests, CA connector errors, missed renewals, and discovery gaps.

**Read**:

- [Common Issues](../troubleshooting/common-issues/) — A certificate is not renewed or installed, errors from the CA, no logs
- [Diagnostics](../troubleshooting/diagnostics/) — Check the servers, the database, the events and the CA, step by step
- [Escalation](../troubleshooting/escalation/) — Open a case in the new portal, and what to send

**Why last**: Venafi troubleshooting maps errors back to policy tree configuration and CA connector state — context established in the Architecture and Operations stages.
