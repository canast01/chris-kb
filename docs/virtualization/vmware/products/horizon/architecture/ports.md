---
description: "Horizon 8 Connection Server ports: 443, 80, 8443, 4172, 4001, 4002, 4100, 4101, 8009, 8472, 22389, from Omnissa's documentation."
tags:
  - horizon
  - vdi
  - networking
  - firewall
  - ports
  - blast
  - pcoip

---
# Horizon — Ports

<div class="kb-summary">
Connection Server ports from Omnissa's firewall rules: HTTPS 443 and HTTP 80, Blast Secure Gateway 8443, PCoIP 4172, JMS 4001 and 4002, JMSIR 4100 and 4101, AJP13 8009, and 8472 and 22389 for Cloud Pod Architecture.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Connection Server

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. The installer can create these Windows Firewall rules. Ports are incoming unless stated.

```mermaid
flowchart LR
    C["Clients"] -->|"443, 8443, 4172"| CS["Connection Server"]
    CS <-->|"4001, 4002, 4100, 4101"| R["Replica servers"]
    CS <-->|"8472, 22389"| P["Other pods (CPA)"]
```

| Protocol | Port | Use |
|---|---|---|
| HTTPS | TCP 443 | Client connections, Horizon Console |
| HTTP | TCP 80 | Redirect to HTTPS |
| HTTPS (Blast) | TCP and UDP 8443 | Blast Secure Gateway |
| PCoIP | TCP 4172 in; UDP 4172 both ways | PCoIP Secure Gateway |
| JMS | TCP 4001, 4002 | Messaging between components |
| JMSIR | TCP 4100, 4101 | Messaging between Connection Servers |
| AJP13 | TCP 8009 | Standard and replica servers |
| HTTPS | TCP 8472 | Cloud Pod Architecture inter-pod traffic |
| HTTP | TCP 22389 | Cloud Pod Architecture global LDAP replication |

Event logging to syslog uses UDP 514 by default.

---

## See also

- [Horizon — Architecture](../how-it-works/)
- [Horizon — Deploy](../../deploy/)
- [Horizon — Operations](../../operations/)
- [Horizon — Troubleshooting](../../troubleshooting/)
- [vCenter — Ports](../../vcenter/architecture/ports.md)
