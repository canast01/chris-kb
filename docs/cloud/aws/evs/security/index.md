---
tags:
  - aws
  - security
  - vmware
description: "Overview of Amazon EVS security: AWS rights, VMware sign-in, encryption and network rules, and which layer protects what."
---
# Amazon EVS: Security

<div class="kb-summary">
EVS has two worlds of rights: AWS and VMware. Someone with rights in only one of them can still destroy everything, so protect both.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

u: "Administrator"
iam: "AWS rights (IAM)"
sso: "VMware rights\n(vCenter, NSX, VCF)"
e: "Environment,\nservers, secrets"
v: "VMs, networks,\nstorage"

u -> iam -> e
u -> sso -> v
e -> v: "deleting the server\ndeletes the VMs"
```

## The five most important things

1. Nobody can stop or delete the hosts in EC2 by mistake.
2. Secrets with VMware passwords are readable by very few people.
3. vCenter, NSX and SDDC Manager can be reached only from the administration network.
4. Everybody signs in with their own account.
5. A copy of the backups is out of reach for all these administrators.

<div class="kb-grid">
  <a class="kb-card" href="access-control/">
    <span class="kb-card-title">Access control</span>
    <span class="kb-card-desc">IAM policies, protected hosts, VMware roles</span>
  </a>
  <a class="kb-card" href="authentication/">
    <span class="kb-card-title">Sign-in</span>
    <span class="kb-card-desc">Directory, second factor, emergency accounts</span>
  </a>
  <a class="kb-card" href="encryption/">
    <span class="kb-card-title">Encryption</span>
    <span class="kb-card-desc">What is encrypted, and what isn't</span>
  </a>
  <a class="kb-card" href="hardening/">
    <span class="kb-card-title">Hardening</span>
    <span class="kb-card-desc">Networks, hosts, logs, checklist</span>
  </a>
</div>
