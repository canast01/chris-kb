---
description: "Aria Suite Lifecycle learning path: reading order through architecture, deployment, operations, security and troubleshooting pages."
tags:
  - aria-lcm
  - learning-path
  - vmware

---
# Aria Suite Lifecycle — Learning Path

<div class="kb-summary">
Recommended reading order for VMware Aria Suite Lifecycle: architecture and ports, deployment, upgrades and day-2 operations, security and troubleshooting.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Reading Order

<!-- b1-asl -->
```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Architecture"
n_d: "Deploy"
n_o: "Operations"
n_s: "Security"
n_t: "Troubleshoot"
n_a -> n_d
n_d -> n_o
n_o -> n_s
n_s -> n_t
```

1. [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md) and
   [Ports](../architecture/ports.md).
2. [Deploy](../deploy/index.md).
3. [Install and Upgrade](../operations/install-upgrade.md), [Procedures](../operations/procedures.md) and
   [Health Checks](../operations/health-checks.md).
4. [Security](../security/index.md).
5. [Troubleshooting](../troubleshooting/index.md).

Broadcom's full 8.18 guide is a free
[PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf).

---

## See also

- [Aria Suite LC — Deploy](../deploy/)
- [Aria Suite LC — Procedures](../operations/procedures/)
- [Aria Suite LC — Common Issues](../troubleshooting/common-issues/)
