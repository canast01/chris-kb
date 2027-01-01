---
description: "Aria Automation learning path: reading order through architecture, deployment, operations, security and troubleshooting pages."
tags:
  - aria-automation
  - learning-path
  - vmware

---
# Aria Automation — Learning Path

<div class="kb-summary">
Recommended reading order for VMware Aria Automation: architecture and sizing, deployment with Aria Suite Lifecycle, day-to-day operations, security and troubleshooting.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Reading Order

<!-- b1-aau -->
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
3. [Health Checks](../operations/health-checks.md), [Procedures](../operations/procedures.md),
   [CLI Reference](../operations/cli-reference.md) and [Install and Upgrade](../operations/install-upgrade.md).
4. [Security](../security/index.md).
5. [Troubleshooting](../troubleshooting/index.md).

Broadcom's full 8.18 guide is a free
[PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf).

---

## See also

- [Aria Automation — Deploy](../deploy/)
- [Aria Automation — Procedures](../operations/procedures/)
- [Aria Automation — Common Issues](../troubleshooting/common-issues/)
