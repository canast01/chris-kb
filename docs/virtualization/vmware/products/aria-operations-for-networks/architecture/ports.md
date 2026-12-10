---
description: "Aria Operations for Networks 6.14 ports: UI, API, CLI, collector and flow traffic, and where Broadcom lists ports."
tags:
  - aria-operations-for-networks
  - vrealize-network-insight
  - vrni
  - networking
  - firewall
  - ports
  - network-visibility

---
# Aria Operations for Networks — Ports

<div class="kb-summary">
Interfaces for Aria Operations for Networks 6.14: the web UI and /api/ni REST API on HTTPS 443 of the platform, the consoleuser CLI over SSH or console, collector-to-platform traffic, and flow exporters sending IPFIX/NetFlow/sFlow to collectors; full port lists are at ports.broadcom.com.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Interfaces

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system. Earlier versions of this page listed API paths that don't exist; they've been removed.

```mermaid
flowchart LR
    A["Admin"] -->|"HTTPS 443"| P["Platform UI, /api/ni"]
    A -->|"SSH, consoleuser"| P
    C["Collector"] --> P
    E["Flow exporters"] -->|"IPFIX, NetFlow, sFlow"| C
```

| Interface | Where |
|---|---|
| Web UI | `https://<platform>` (first sign-in as `admin@local`) |
| REST API | `https://<platform>/api/ni/...`; interactive docs at `/doc-api/index.html` |
| CLI | SSH or console as `consoleuser` |
| Flows | Sent by vCenter, NSX or physical devices to the collector |

## Full Port Lists

Broadcom publishes the port lists at [ports.broadcom.com](https://ports.broadcom.com/). Check them for your version
before you open firewalls.

---

## See also

- [Aria Operations for Networks — Architecture](../how-it-works/)
- [Aria Operations for Networks — Deploy](../../deploy/)
- [Aria Operations — Ports](../../aria-operations/architecture/ports.md)
- [NSX — Ports](../../nsx/architecture/ports.md)
- [vCenter — Ports](../../vcenter/architecture/ports.md)
