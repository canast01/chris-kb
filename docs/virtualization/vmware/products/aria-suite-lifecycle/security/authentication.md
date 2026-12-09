---
description: "Aria Suite Lifecycle authentication: admin@local, VMware Identity Manager users and appliance accounts, from Broadcom's 8.18 documentation."
tags:
  - aria-lcm
  - security
  - vmware

---
# Aria Suite Lifecycle — Authentication

<div class="kb-summary">
How people sign in to VMware Aria Suite Lifecycle 8.18: the built-in admin@local application administrator, and directory users through VMware Identity Manager once it's set up in the global environment.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    A["admin@local"] --> L["Aria Suite Lifecycle"]
    D["Directory users"] --> I["VMware Identity<br/>Manager"] --> L
```

## Accounts

- **admin@local** is the built-in application administrator. It's the only account with every right in Identity and
  Tenant Management and the only provider admin for tenants.
- Directory users sign in through **VMware Identity Manager** once it's deployed in the global environment.
- The appliance's own accounts are **root**, **sshuser** and the admin user; change their passwords through Lifecycle's
  settings.

API calls authenticate with the administrator's user name and password, according to the guide.

---

## See also

- [Aria Suite Lifecycle — Access Control](../access-control/)
- [Aria Suite Lifecycle — Hardening](../hardening/)
