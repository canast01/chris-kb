---
tags:
  - architecture
  - security
description: "How Venafi is built: equal servers behind a load balancer, one SQL Server database, certificate authorities, and the servers that get certificates."
---
# Venafi — Architecture

<div class="kb-summary">
How Venafi is built, what it connects to, and a simple standard for certificates.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform)*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Policy tree, CA connectors, certificate lifecycle, HA topology, and network requirements.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Integration with other platforms and external systems.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Sizing guidelines, design standards, and best practices.</span>
</a>

</div>

## Main Parts

| Part | What it does |
|---|---|
| Venafi servers | Ask CAs for certificates, install and renew them. All are equal |
| Website and API | For people and programs |
| Logging | Events, emails and syslog |
| SQL Server | Keeps all data |
| Encryption key | Protects the private keys in the database |

More: [How it works](how-it-works/index.md).

## Overview

```d2
direction: down

a: "Security administrator" {shape: rectangle}
t: "Venafi Trust\nProtection Platform" {shape: rectangle}
ds: "Discovery\nfinds existing certificates" {shape: rectangle}
ca: "Certificate authorities\nAD CS, DigiCert, Sectigo" {shape: rectangle}
i: "Servers and load balancers" {shape: rectangle}
s: "SIEM and monitoring" {shape: rectangle}

a -> t: "web console"
ds -> t: "found certificates"
t -> ca: "requests certificates"
t -> i: "installs and renews"
t -> s: "events"
```
