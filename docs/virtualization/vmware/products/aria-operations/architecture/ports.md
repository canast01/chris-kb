---
description: "Aria Operations ports: Broadcom's Ports and Protocols reference, 443 for the UI and API, and the documented load balancer health check, from the 8.18 documentation."
tags:
  - aria-operations
  - vrops
  - networking
  - firewall
  - ports
  - monitoring

---
# Aria Operations — Ports

<div class="kb-summary">
Where to find VMware Aria Operations 8.18 port requirements: Broadcom's guide points to the Ports and Protocols site rather than listing them. It does document the load balancer health check on 443.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Where the Ports Are

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. The guide says the most up-to-date port information is on Broadcom's **Ports and Protocols** site
so this page doesn't copy a table that could go out of date. Earlier versions of this page had a
table we couldn't trace to Broadcom's documents; it's been removed.

```mermaid
flowchart LR
    U["Users and API"] -->|"443"| LB["Load balancer<br/>(optional)"] -->|"443"| N["Analytics nodes"]
    CP["Cloud proxies"] -->|"one-way to cluster"| N
```

## What the Guide Shows

- The UI, admin interface (`/admin`) and REST API (`/suite-api`) use HTTPS on 443.
- Cloud proxies make one-way connections from the remote site to the cluster.
- Load balancer health check from the guide's HAProxy example: TCP 443 with SSL, sending
  `GET /suite-api/api/deployment/node/status?services=api&services=adminui&services=ui` and expecting `ONLINE`.

---

## See also

- [Aria Operations — Architecture](../how-it-works/)
- [Aria Operations — Deploy](../../deploy/)
- [Aria Operations — Operations](../../operations/)
- [Aria Automation — Ports](../../aria-automation/architecture/ports.md)
- [vCenter — Ports](../../vcenter/architecture/ports.md)
