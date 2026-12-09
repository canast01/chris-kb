---
description: "Aria Suite Lifecycle security overview: accounts, passwords, SSH, certificates and hardening, from Broadcom's 8.18 documentation."
tags:
  - aria-lcm
  - security
  - vmware

---
# Aria Suite Lifecycle — Security

<div class="kb-summary">
Security for VMware Aria Suite Lifecycle 8.18: the admin@local account and VMware Identity Manager sign-in, appliance passwords and SSH, certificates in the Locker, and hardening from Broadcom's guide.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. Lifecycle holds credentials for every product it manages, so protect its accounts carefully.

```mermaid
flowchart LR
    U["Admins"] --> A["admin@local or<br/>vIDM users"] --> L["Aria Suite Lifecycle"] --> K["Locker: certs,<br/>licenses, passwords"]
```

## Pages

- [Authentication](authentication.md): admin@local and VMware Identity Manager users
- [Access Control](access-control.md): roles
- [Encryption](encryption.md): certificates and the Locker
- [Hardening](hardening.md): passwords, SSH and ports
