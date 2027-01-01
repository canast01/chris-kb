---
description: "Aria Suite Lifecycle procedures: product patches, scale out and up, product logs, inventory sync and environment export, from Broadcom's 8.18 documentation."
tags:
  - aria-lcm
  - operations
  - vmware

---
# Aria Suite Lifecycle — Procedures

<div class="kb-summary">
Procedures for VMware Aria Suite Lifecycle 8.18 from Broadcom's documentation: patching products, scaling them out or up, downloading product logs, inventory sync and exporting an environment's configuration.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. Take snapshots of the products you change. Each action runs as a request; follow it in **Requests**.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Snapshot"
n_b: "Start action\non product card"
n_c: "Follow request"
n_d: "Verify product"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

**Patch a product**

1. **Lifecycle Operations > Settings > Binary Mappings > Patch Binaries**: map the patch (download it from the Broadcom
   Support Portal and place it in the appliance's data folder for offline use).
2. On the environment page, start the patch from the product card, choose the patch and **Install**.
3. Follow the request in **Requests**.

**Scale out or scale up a product**

Use the product card's day-2 actions, as described in "Scale out VMware Aria Suite products" and "Scale up VMware Aria
Suite products".

**Download product logs**

Use **Download private cloud product logs** on the environment.

**Inventory sync**

Run an inventory sync after changes made outside Lifecycle, so its view of the products is current.

**Export an environment**

**Export a private cloud environment configuration file** saves the environment's settings as JSON.

## Verify

- The request finishes, and the product works and shows the expected version

---

## See also

- [Aria Suite Lifecycle — Health Checks](../health-checks/)
- [Aria Suite Lifecycle — Common Issues](../../troubleshooting/common-issues/)
- [Aria Suite Lifecycle — CLI Reference](../cli-reference/)
