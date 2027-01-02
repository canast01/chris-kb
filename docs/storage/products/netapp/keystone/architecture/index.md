---
tags:
  - architecture
  - netapp
description: "Keystone STaaS architecture reference — how the service, Collector, billing and integrations fit together."
---
# Keystone — Architecture

<div class="kb-summary">
Keystone STaaS architecture reference — how the service, Collector, billing and integrations fit together.

*Applies to: Keystone STaaS*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Who runs the service, how usage is collected and how billing works.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Dashboards, the API, ITSM tools and cloud storage.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Choosing service levels, naming volumes and planning capacity.</span></a>
</div>

## In one picture

```d2
direction: down

storage_systems: "Storage systems" {shape: rectangle}
usage_collection: "Usage collection" {shape: rectangle}
netapp_billing: "NetApp billing" {shape: rectangle}
dashboard_and_invoices: "Dashboard and invoices" {shape: rectangle}

storage_systems -> usage_collection
usage_collection -> netapp_billing
netapp_billing -> dashboard_and_invoices
```


NetApp sets performance targets for **each storage system**, not for each TB. See
[Service Levels](../service-levels/) for the current targets and minimum capacities.
