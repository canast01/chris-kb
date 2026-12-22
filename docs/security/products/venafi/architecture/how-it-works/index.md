---
tags:
  - architecture
  - security
description: "Venafi Trust Protection Platform (TPP) is the enterprise certificate lifecycle management system. It enforces certificate policy, integrates with multiple..."
---
# Venafi — How It Works

<div class="kb-summary">
Venafi Trust Protection Platform (TPP) is the enterprise certificate lifecycle management system. It enforces certificate policy, integrates with multiple CA backends, automates renewal, and provides visibility across all managed certificates.

*Applies to: Venafi TLS Protect*
</div>

 The SaaS equivalent is Venafi as a Service (VaaS / TLS Protect Cloud).

---

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Component Overview

| Component | Role | Deployment |
|---|---|---|
| Policy Server | Lifecycle management, CA integration, policy enforcement | On-prem VM (primary + secondary) |
| Edge Proxy | Certificate discovery across segmented networks | Lightweight on-prem agent |
| Log Server | Audit event aggregation and SIEM forwarding | On-prem VM or syslog target |
| VaaS / TLS Protect Cloud | SaaS alternative to TPP | Hosted by Venafi |
| CA Connectors | Integration adapters for ADCS, DigiCert, Entrust | Configured on Policy Server |
| Venafi SDK / REST API | Automation and integration interface | Consumed by CI/CD and scripts |

---

## Trust Protection Platform Topology

```d2
direction: down

a: "Security administrator" {shape: rectangle}
t: "Venafi Trust\nProtection Platform" {shape: rectangle}
ds: "Discovery\nfinds existing certificates" {shape: rectangle}
ca: "Certificate authorities\nAD CS, DigiCert, Entrust" {shape: rectangle}
i: "Servers and load balancers" {shape: rectangle}
s: "SIEM and monitoring" {shape: rectangle}

a -> t: "web console"
ds -> t: "found certificates"
t -> ca: "requests certificates"
t -> i: "installs and renews"
t -> s: "events"
```

---

## Policy Tree Structure

The Venafi policy tree (`\VED\Policy\`) organises certificates into folders that apply inheritance-based policy. Certificates inherit policy settings from parent folders unless explicitly overridden.

![Venafi — How It Works — Diagram](../../../../../assets/security-venafi-architecture-how-it-works-diagram.svg)

Policy folder settings:

- CA template / connector to use for issuance
- Validity period and renewal window
- Key algorithm and minimum key size
- Required SANs and prohibited wildcard usage
- Approval workflow (auto-issue vs. manual approval)
- Notification contacts for expiry alerts

---

## CA Connectors

| CA Type | Connector | Notes |
|---|---|---|
| Microsoft ADCS | ADCS connector (built-in) | Requires CES/CEP or direct RPC access to CA |
| DigiCert | DigiCert connector | Requires DigiCert API key; supports OV/EV/DV |
| Entrust | Entrust connector | Requires Entrust API key and client credentials |
| Let's Encrypt | ACME connector | HTTP-01 or DNS-01 challenge; requires accessible validation endpoint |
| Internal standalone CA | Generic PKCS#10 / SCEP | For CAs without a native connector |

```d2
direction: right

t: "Venafi Trust\nProtection Platform" {shape: rectangle}
a: "Microsoft AD CS\ninternal" {shape: rectangle}
dg: "DigiCert\npublic" {shape: rectangle}
e: "Entrust\npublic" {shape: rectangle}
l: "ACME CA\nfor example Let's Encrypt" {shape: rectangle}
v: "HashiCorp Vault PKI\nshort-lived" {shape: rectangle}

t -> a: "DCOM"
t -> dg: "REST API"
t -> e: "API"
t -> l: "ACME"
t -> v: "REST API"
```

---

## Certificate Lifecycle Flow

```d2
direction: down

r: "Certificate request" {shape: rectangle}
p: "Does it meet\nthe policy?" {shape: diamond}
x: "Rejected, with the reason" {shape: rectangle}
a: "Is approval\nneeded?" {shape: diamond}
ap: "Approved?" {shape: diamond}
c: "CA issues the certificate" {shape: rectangle}
s: "Venafi stores it and\nwatches the expiry date" {shape: rectangle}
n: "Renewal is due" {shape: rectangle}
v: "Revoke it at the CA\nand request a new one" {shape: rectangle}

r -> p
p -> x: "No"
p -> a: "Yes"
a -> c: "No"
a -> ap: "Yes"
ap -> c: "Yes"
ap -> x: "No"
c -> s
s -> n: "close to expiry"
n -> c: "new request"
s -> v: "key compromised"
```

---

## High Availability

Venafi TPP is deployed as a primary + secondary pair sharing a common Microsoft SQL Server backend.

```d2
direction: right

client: "API Consumers\n(CI-CD / scripts / UI" {shape: rectangle}
lb: "Load Balancer / VIP\n(venafi.corp.example.com" {shape: rectangle}
tppPrimary: "TPP Primary Node\n(active" {shape: rectangle}
tppSecondary: "TPP Secondary Node\n(active" {shape: rectangle}
sqlAG: "SQL Server\n(Always On AG preferred" {shape: rectangle}
edgeProxy: "Edge Proxy\n(segmented network" {shape: rectangle}
admin: "Security Admin\n(portal" {shape: rectangle}

client -> lb
lb -> tppPrimary
lb -> tppSecondary
tppPrimary -> sqlAG
tppSecondary -> sqlAG
edgeProxy -> lb
admin -> lb
```

Both nodes are active; the load balancer distributes requests. SQL Server is the single source of truth — both nodes are stateless with respect to certificate data. If one node fails, the load balancer routes all traffic to the remaining node.

```powershell
Get-Service -Name "Venafi*" | Select-Object Name, Status
Test-NetConnection -ComputerName sql01.corp.example.com -Port 1433
```

---

## Network Requirements

| Source | Destination | Port | Purpose |
|---|---|---|---|
| TPP Policy Server | ADCS (CES endpoint) | TCP 443 | Certificate enrolment |
| TPP Policy Server | DigiCert / Entrust APIs | TCP 443 | External CA issuance |
| TPP Policy Server | SQL Server | TCP 1433 | Database backend |
| Edge Proxy | TPP Policy Server | TCP 443 | Proxy registration and data sync |
| Admin / CI-CD | TPP Policy Server | TCP 443 | REST API and web UI |
| TPP Log Server | Splunk / SIEM | TCP 514 / 6514 | Syslog event forwarding |

---

## REST API Access

Venafi TPP exposes a REST API at `https://<tpp-fqdn>/vedsdk/`.

Use the API guide for your exact version. `vcert` sends the token as `Authorization: Bearer <token>`. Don't put passwords in commands, and **keep certificate checks on**. For a tested read-only example, see [Scripts](../../operations/scripts/).
