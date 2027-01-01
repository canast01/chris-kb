---
description: "Deploying Aria Automation 8.18: Easy Installer or Aria Suite Lifecycle, Workspace ONE Access, first configuration, from Broadcom's documentation."
tags:
  - aria-automation
  - deployment
  - vmware
search:
  boost: 1.5

---
# Aria Automation — Deploy

<div class="kb-summary">
Deploying VMware Aria Automation 8.18: it's installed by Aria Suite Lifecycle, either with the Easy Installer (Lifecycle, Workspace ONE Access and Automation together) or from an existing Lifecycle environment, then configured with cloud accounts, cloud zones and projects.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system.

- Choose a small (one node) or large (three nodes plus load balancers) deployment, and size it
  ([Design Standards](../architecture/design-standards.md)).
- Prepare DNS names, IP addresses, NTP, certificates and load balancer VIPs; avoid the reserved `10.244.0.0/22` and
  `10.244.4.0/22` ranges.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Easy Installer or\nLifecycle environment"
n_b: "Workspace ONE Access\n(new or imported)"
n_c: "Deploy Aria\nAutomation"
n_d: "Cloud accounts,\nzones, projects"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Steps

1. Run the **Easy Installer** (installs Lifecycle, Workspace ONE Access and Aria Automation), or add Aria Automation to
   an environment in Aria Suite Lifecycle.
2. Import an existing Workspace ONE Access or deploy a new one; it's required for identity.
3. Let Lifecycle deploy the appliances and follow the request to completion.
4. Sign in to Aria Automation, open **Automation Assembler** and add cloud accounts
   (**Infrastructure > Connections > Cloud Accounts**), cloud zones and projects.

## Verify

- `kubectl get pods --all-namespaces` on an appliance shows every service Running or Completed, and the console opens

---

## See also

- [Aria Automation — How It Works](../architecture/how-it-works/)
- [Aria Automation — Health Checks](../operations/health-checks/)
- [Aria Automation — Common Issues](../troubleshooting/common-issues/)
