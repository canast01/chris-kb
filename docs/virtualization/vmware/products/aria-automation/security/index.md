---
description: "Aria Automation security overview: identity, roles, certificates, FIPS and root account, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - security
  - vmware

---
# Aria Automation — Security

<div class="kb-summary">
Security for VMware Aria Automation 8.18: identity through Workspace ONE Access, organization, service and project roles, certificates managed with Aria Suite Lifecycle and vracli, FIPS, and protecting the root account.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. Aria Automation holds credentials for every cloud account it manages, so protect administrator roles
carefully.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "Users"
n_i: "Workspace ONE\nAccess"
n_r: "Organization, service\nand project roles"
n_a: "Aria Automation"
n_l: "Lifecycle"
n_c: "Certificates,\npasswords"
n_u -> n_i
n_i -> n_r
n_r -> n_a
n_l -> n_c
n_c -> n_a
```

## Pages

- [Authentication](authentication.md): Workspace ONE Access
- [Access Control](access-control.md): roles
- [Encryption](encryption.md): certificates and FIPS
- [Hardening](hardening.md): root account, SSH and network
