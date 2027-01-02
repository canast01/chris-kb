---
tags:
  - security
description: "How to manage OpenShift access, sign-in, encryption, workload security and audit logs."
---
# OpenShift — Security

<div class="kb-summary">
How to manage OpenShift access, sign-in, encryption, workload security and audit logs.

*Applies to: OpenShift Container Platform 4.22*
</div>

<div class="kb-grid">
  <a class="kb-card" href="access-control/">
    <span class="kb-card-title">Access Control</span>
    <span class="kb-card-desc">RBAC, groups, service accounts, and project isolation</span>
  </a>
  <a class="kb-card" href="authentication/">
    <span class="kb-card-title">Authentication</span>
    <span class="kb-card-desc">OAuth server, LDAP, HTPasswd, and OpenID Connect identity providers</span>
  </a>
  <a class="kb-card" href="encryption/">
    <span class="kb-card-title">Encryption</span>
    <span class="kb-card-desc">etcd encryption, certificates, private CAs and image signatures</span>
  </a>
  <a class="kb-card" href="hardening/">
    <span class="kb-card-title">Hardening</span>
    <span class="kb-card-desc">SCCs, pod security, network rules, compliance scans and audit logs</span>
  </a>
</div>

## In one picture

```d2
direction: down

access: "Access" {shape: rectangle}
sign_in: "Sign-in" {shape: rectangle}
encryption: "Encryption" {shape: rectangle}
workloads_and_nodes: "Workloads and nodes" {shape: rectangle}
audit_and_review: "Audit and review" {shape: rectangle}

access -> sign_in
sign_in -> encryption
encryption -> workloads_and_nodes
workloads_and_nodes -> audit_and_review
```


