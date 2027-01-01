---
description: "Aria Automation known limits: reserved network ranges, layer 2 adjacency, vracli reset vidm, load balancer settings and release known issues, from Broadcom's 8.18 documentation."
tags:
  - troubleshooting
  - aria-automation
  - vmware
  - known-issues

---
# Aria Automation — Known Issues

<div class="kb-summary">
Known limits of VMware Aria Automation 8.18 stated in Broadcom's documentation, and where each release's known issues are listed.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. The issues earlier versions of this page listed couldn't be traced to Broadcom's documents and have been
removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_l: "Limit"
n_g: "8.18 guide"
n_r: "Release issues"
n_n: "Release notes"
n_l -> n_g
n_r -> n_n
```

| Limit | Details |
|---|---|
| Reserved networks | `10.244.0.0/22` and `10.244.4.0/22` can't be used by appliances or the services they reach, unless changed with `vracli network k8s-subnets` |
| Layer 2 | All components must be layer 2 adjacent |
| `vracli reset vidm` | Resets Workspace ONE Access settings and breaks user-to-resource links |
| F5 OneConnect | Not recommended with SSL pass-through; can fail provisioning |
| Upgrades | Only through Aria Suite Lifecycle |

## Release Issues

Each release's known and resolved issues are in Broadcom's
[8.18 documentation](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf).

---

## See also

- [VMware Aria Automation — Common Issues](../common-issues/)
- [VMware Aria Suite Lifecycle — Known Issues](../../aria-suite-lifecycle/troubleshooting/known-issues.md)
- [VMware vCenter — Known Issues](../../vcenter/troubleshooting/known-issues.md)
