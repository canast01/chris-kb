---
tags:
  - architecture
  - netapp
description: "SnapCenter architecture reference — topology, HA options, components, connectivity ports, plugin model, and sizing guidelines."
---
# SnapCenter — Architecture

<div class="kb-summary">
SnapCenter architecture reference — topology, HA options, components, connectivity ports, plugin model, and sizing guidelines.

*Applies to: NetApp SnapCenter 6.2*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Topology, HA options, components, connectivity ports, plugins, and sizing guidelines.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Integration with ONTAP, VMware, Active Directory, and external systems.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Naming conventions, build baseline, and configuration checklist.</span></a>
</div>

## In one picture

```d2
direction: down

snapcenter_server: "SnapCenter Server" {shape: rectangle}
application_plug_in: "Application plug-in" {shape: rectangle}
application_and_ontap_storage: "Application and ONTAP storage" {shape: rectangle}

snapcenter_server -> application_plug_in
application_plug_in -> application_and_ontap_storage
```


SnapCenter Server runs on Windows or Linux. See [How It Works](how-it-works/) for details.
