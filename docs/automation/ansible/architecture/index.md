---
tags:
  - ansible
  - architecture
description: "How Ansible is built: control node, inventory, playbooks, modules, collections and Ansible Automation Platform."
---
# Ansible — Architecture

<div class="kb-summary">
The parts of Ansible, and how they work together without an agent.
</div>


<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>What happens in a run, which variable wins, and exit codes.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>VMware, Vault, GitHub Actions, ServiceNow and more.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Our rules for a safe and simple project.</span>
</a>

</div>

## How the Parts Fit Together

```d2
direction: right
g: "Git\nplaybooks and inventory"
c: "Control node\nor the platform"
s: "Servers and devices\nno agent"
v: "Vault\npasswords"
g -> c
v -> c
c -> s: "SSH, WinRM or API"
```

| Part | What it does |
|---|---|
| Control node | Ansible runs here |
| Managed node | A server or device that Ansible changes. It needs no agent |
| Inventory | The list of servers, in groups |
| Playbook | Says what to do, on which group |
| Module | A ready-made tool for one job |
| Role | Tasks, templates and defaults that you can use again |
| Collection | A package of modules and roles |
| Ansible Automation Platform | Website, API, roles for people, and schedules. It runs Ansible for a team |

More: [How it works](how-it-works/index.md).

## See also

- [Ports](ports.md)
- [Environment Setup](../deploy/index.md)
- [Hardening](../security/hardening/index.md)
