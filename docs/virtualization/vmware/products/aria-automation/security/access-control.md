---
description: "Aria Automation access control: organization roles, service roles, project roles and custom roles, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - security
  - vmware

---
# Aria Automation — Access Control

<div class="kb-summary">
Access control in VMware Aria Automation 8.18: organization roles (Owner, Member), service roles for Assembler, Service Broker, Pipelines and the other services, and project roles that limit what users can deploy and where.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_o: "Organization role\n(Owner, Member)"
n_s: "Service roles\n(Administrator, User, Viewer)"
n_p: "Project roles\n(Administrator, Member, Viewer)"
n_o -> n_s
n_s -> n_p
```

## Role Types

| Level | Examples |
|---|---|
| Organization | Organization Owner, Organization Member |
| Service | Assembler Administrator, User or Viewer; Service Broker Administrator, User or Viewer; Pipelines Administrator, Developer, Executor, User or Viewer |
| Project | Project Administrator, Member, Viewer |
| Custom roles | Fine-grained permissions you define |

Assign roles in **Identity & Access Management** and in each project.

## Good Practice

- Give roles to groups, not individuals.
- Keep Organization Owner and service administrator roles to a few people.
- Use projects to limit where users can deploy.

---

## See also

- [Aria Automation — Authentication](../authentication/)
- [Aria Automation — Hardening](../hardening/)
