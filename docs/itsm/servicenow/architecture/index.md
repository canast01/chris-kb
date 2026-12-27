---
tags:
  - servicenow
  - architecture
description: "ServiceNow architecture overview: instances, tables, MID Servers, ports, integrations and naming standards."
---
# ServiceNow — Architecture

<div class="kb-summary">
ServiceNow runs in the vendor's data centers. Only the MID Server is in your own network, and it always connects from the inside to the outside.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Instances, tables, roles, business rules and update sets.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>REST, import sets, MID Server, directory and email.</span></a>
<a class="kb-card" href="ports/"><strong>Ports</strong><span>What the firewall has to allow, with tests.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Names, priorities and rules for changing the platform.</span></a>
</div>

## The parts

| Part | Where | Who looks after it |
|---|---|---|
| Instance: application and database | ServiceNow's data centers | ServiceNow: hardware, system, backup. **You:** settings, users, data |
| MID Server | Your network | You: server, account, network |
| Directory, monitoring, other systems | Your network or cloud | You |
