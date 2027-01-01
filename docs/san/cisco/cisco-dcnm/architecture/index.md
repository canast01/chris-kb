---
tags:
  - architecture
  - san
description: "Cisco DCNM 11.x is the last standalone SAN management appliance for Cisco MDS environments."
---
# Cisco DCNM — Architecture

<div class="kb-summary">
Cisco DCNM 11.x is the last standalone SAN management appliance for Cisco MDS environments. Starting with version 12 (2021), it was renamed Nexus Dashboard Fabric Controller (NDFC) and now runs as an application on the Cisco Nexus Dashboard platform.

*Applies to: Cisco MDS · Nexus*
</div>

![Cisco DCNM — Architecture — Diagram](../../../../assets/san-cisco-cisco-dcnm-architecture-diagram.svg)
![Cisco DCNM Architecture](../../../../assets/cisco-dcnm-architecture-overview.svg)

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>How it works, integrations, and design standards.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Integration with MDS switches, LDAP, and SIEM.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Deployment model selection, sizing, and HA configuration standards.</span></a>
</div>

## Deployment Models

| Model | Description | HA |
|---|---|---|
| Standalone | One DCNM server | None |
| Native HA | Two appliances (OVA/ISO). Each has its own built-in database, kept the same all the time | Yes |
| Federation | Several Windows or Linux servers that share one database | Yes, while the database is up |

