---
tags:
  - security
  - vmware
  - vsphere-replication
description: "How to protect replication, recovery access, encryption and certificates."
---
# vSphere Replication — Security

<div class="kb-summary">
How to protect replication, recovery access, encryption and certificates.

*Applies to: vSphere Replication 9.0.x*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="authentication/">
  <strong>Authentication</strong>
  <span>Accounts, site connections, certificates and API sign-in.</span>
</a>

<a class="kb-card" href="access-control/">
  <strong>Access Control</strong>
  <span>Roles, permissions, and least privilege access.</span>
</a>

<a class="kb-card" href="encryption/">
  <strong>Encryption</strong>
  <span>Data encryption and certificate management.</span>
</a>

<a class="kb-card" href="hardening/">
  <strong>Hardening</strong>
  <span>Securing access without blocking replication.</span>
</a>

</div>

## In one picture

```d2
direction: down

limit_access: "Limit access" {shape: rectangle}
protect_traffic: "Protect traffic" {shape: rectangle}
check_keys_and_certificates: "Check keys and certificates" {shape: rectangle}
test_safely: "Test safely" {shape: rectangle}

limit_access -> protect_traffic
protect_traffic -> check_keys_and_certificates
check_keys_and_certificates -> test_safely
```


