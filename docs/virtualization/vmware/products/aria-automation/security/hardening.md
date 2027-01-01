---
description: "Aria Automation hardening: root password, SSH, network and ports, FIPS and Lifecycle password management, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - security
  - vmware

---
# Aria Automation — Hardening

<div class="kb-summary">
Hardening VMware Aria Automation 8.18: protect and track the root password (Broadcom documents a GRUB-based reset if it's lost), keep SSH use to administrators, keep appliances layer 2 adjacent with only the documented ports open, and turn on FIPS if required.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page had hardening commands we couldn't find in Broadcom's guide; they've been
removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Root password\nin a vault"
n_b: "SSH for admins\nonly"
n_c: "Documented\nports only"
n_d: "FIPS if\nrequired"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Checklist

1. Store the root password in a vault and manage passwords through Aria Suite Lifecycle (KB 92245).
2. If the root password is lost, Broadcom's guide documents a reset through the GRUB boot menu from the vCenter console
   ("How do I reset the root password").
3. Limit SSH to administrators who need it.
4. Open only the [documented ports](../architecture/ports.md); the cluster ports are needed only between appliances.
5. Turn on FIPS with `vracli security fips` if your policy requires it.
6. Review Organization Owner and administrator role holders regularly.

---

## See also

- [Aria Automation — Access Control](../access-control/)
- [Aria Automation — Authentication](../authentication/)
- [Aria Automation — Health Checks](../../operations/health-checks/)
