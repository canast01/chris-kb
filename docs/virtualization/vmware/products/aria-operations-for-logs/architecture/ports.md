---
description: "Aria Operations for Logs ports: syslog 514/1514/6514, Ingestion API 9000/9543, UI 80/443, and primary node ports 16520-16580, 59778 and 12543, from Broadcom's 8.18 documentation."
tags:
  - aria-operations-for-logs
  - vrli
  - log-insight
  - networking
  - firewall
  - ports
  - logging

---
# Aria Operations for Logs — Ports

<div class="kb-summary">
The ports VMware Aria Operations for Logs 8.18 needs, from Broadcom's firewall recommendations: syslog and Ingestion API ports for sources, 80 and 443 for the web interface, and ports that only workers should reach on the primary node.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Firewall Recommendations

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. Broadcom's [Ports and Protocols tool](https://ports.broadcom.com/) has the full list, including integrations.

```mermaid
flowchart LR
    S["Log sources"] -->|"514, 1514, 6514,<br/>9000, 9543"| N["Cluster nodes"]
    U["Users"] -->|"80, 443"| N
    W["Worker nodes"] -->|"16520-16580,<br/>59778, 12543"| P["Primary node"]
```

| Port | From | Purpose |
|---|---|---|
| 514/UDP, 514/TCP | Log sources | Syslog |
| 1514/TCP, 6514/TCP | Log sources | Syslog over TLS |
| 9000/TCP | Agents, API clients | Ingestion API |
| 9543/TCP | Agents, API clients | Ingestion API over TLS |
| 80/TCP, 443/TCP | Users | Web interface |
| 16520–16580/TCP | Worker nodes → primary | Thrift RPC |
| 59778/TCP | Worker nodes → primary | log4j server |
| 12543/TCP | Worker nodes → primary | Database server |

Open the last three only on the primary node, from the workers. SSH (22) is needed only for admin tasks on the appliance.
Place the nodes on a management network behind a firewall.

---

## See also

- [Aria Operations for Logs — Architecture](../how-it-works/)
- [Aria Operations for Logs — Deploy](../../deploy/)
- [Aria Operations — Ports](../../aria-operations/architecture/ports.md)
- [vCenter — Ports](../../vcenter/architecture/ports.md)
