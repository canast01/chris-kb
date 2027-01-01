---
description: "Aria Suite Lifecycle known limits: VMware Identity Manager 3.3 only, upgrade ISO type, private repository authentication and SSH defaults, from Broadcom's 8.18 documentation."
tags:
  - troubleshooting
  - aria-suite-lifecycle
  - vmware
  - known-issues

---
# Aria Suite Lifecycle — Known Issues

<div class="kb-summary">
Known limits of VMware Aria Suite Lifecycle 8.18 stated in Broadcom's documentation, and where to find each patch's known issues.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. The issues earlier versions of this page listed couldn't be traced to Broadcom's documents and have been
removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_l: "Limit"
n_g: "8.18 guide"
n_p: "Patch issues"
n_r: "Patch release notes"
n_l -> n_g
n_p -> n_r
```

| Limit | Details |
|---|---|
| Workspace ONE Access 20.x and later | Not supported; Lifecycle uses VMware Identity Manager 3.3 |
| Upgrade ISO | The Aria Automation Easy Installer ISO can't upgrade Lifecycle; use the updaterepo ISO |
| Private upgrade repository | Mustn't need authentication to read files |
| SSH on installed products | On by default; turn it off using each product's hardening guide |
| Running requests during upgrade | The upgrade reboots the appliance and can corrupt running requests |

## Patch Issues

Each patch's release notes in Broadcom's [8.18 documentation](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)
list its known issues.

---

## See also

- [VMware Aria Suite Lifecycle — Common Issues](../common-issues/)
- [VMware Aria Automation — Known Issues](../../aria-automation/troubleshooting/known-issues.md)
- [VMware Aria Operations — Known Issues](../../aria-operations/troubleshooting/known-issues.md)
