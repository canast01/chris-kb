---
description: "How Aria Automation works: services, cloud accounts, cloud zones, projects, cloud templates, catalog and extensibility, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-automation
  - vmware

---
# Aria Automation — How It Works

<div class="kb-summary">
How VMware Aria Automation works: cloud accounts connect endpoints, cloud zones and projects decide where and for whom resources are placed, cloud templates in Automation Assembler describe deployments, Service Broker publishes them in a catalog, and Orchestrator and ABX actions extend them.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Services

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_ca: "Cloud accounts"
n_cz: "Cloud zones"
n_p: "Projects"
n_t: "Cloud templates\n(Assembler)"
n_sb: "Catalog\n(Service Broker)"
n_d: "Deployments"
n_x: "Orchestrator, ABX"
n_ca -> n_cz
n_cz -> n_p
n_p -> n_t
n_t -> n_sb
n_sb -> n_d
n_x -> n_d {style.stroke-dash: 4}
```

| Service | What it does |
|---|---|
| Automation Assembler | Cloud accounts, cloud zones, projects, cloud templates and deployments |
| Automation Service Broker | Self-service catalog, content sources and policies (approval, day-2, lease) |
| Automation Pipelines | Release pipelines for applications and templates |
| Automation Orchestrator | Workflows for extensibility and integration |
| Automation Config | Configuration management (Salt-based) |

## On the Appliance

The services run as Kubernetes pods on each appliance. In a three-node cluster you should see three instances of every
service when it's healthy.

---

## See also

- [Aria Automation — Standards](../design-standards/)
- [Aria Automation — Deploy](../../deploy/)
- [Aria Automation — Integrations](../integrations/)
