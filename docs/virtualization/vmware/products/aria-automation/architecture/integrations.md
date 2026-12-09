---
description: "Aria Automation integrations: cloud accounts, Workspace ONE Access, Lifecycle, log forwarding, Orchestrator and source control, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-automation
  - vmware
---
# Aria Automation — Integrations

<div class="kb-summary">
What VMware Aria Automation 8.18 integrates with: cloud accounts (vCenter, NSX, public clouds), Workspace ONE Access for identity, Aria Suite Lifecycle for lifecycle, Aria Operations for Logs for log forwarding, Automation Orchestrator, and source control for templates.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Integrations

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    A["Aria Automation"] --> C["Cloud accounts"]
    A --> I["Workspace ONE Access"]
    A --> O["Orchestrator"]
    A --> L["Ops for Logs<br/>(vracli vrli set)"]
    S["Aria Suite Lifecycle"] --> A
```

| Integration | Use |
|---|---|
| Cloud accounts | vCenter, NSX, AWS, Azure, Google Cloud and others where resources are deployed |
| Workspace ONE Access | Users, groups and sign-in; required at installation |
| Aria Suite Lifecycle | Installs, upgrades, certificates and passwords |
| Aria Operations for Logs | Log forwarding with `vracli vrli set https://<fqdn>:9543` |
| Automation Orchestrator | Workflows for extensibility |
| Integrations (Git, IPAM, Ansible and others) | Added under **Infrastructure > Connections > Integrations** in Assembler |

---

## See also

- [Aria Automation — How It Works](../how-it-works/)
- [Aria Automation — Deploy](../../deploy/)
