---
description: "Aria Operations for Networks 6.14 integrations: supported data sources, the Python SDK and VCF 9 naming, from Broadcom's documentation."
tags:
  - architecture
  - aria-networks
  - vmware
---
# Aria Operations for Networks — Integrations

<div class="kb-summary">
What Aria Operations for Networks 6.14 can collect from: VMware managers (vCenter, NSX, VMware Cloud and VMware SD-WAN), public cloud accounts, containers, firewalls, converged infrastructure, routers and switches, load balancers, DNS, CMDBs, log servers and physical flow collectors; and how it's named in VCF 9.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Data Sources

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    V["vCenter, NSX"] --> C["Collector"]
    N["Switches, routers,<br/>firewalls"] --> C
    K["Clouds, containers,<br/>CMDB, DNS"] --> C
```

The guide's **Supported Products and Versions** chapter lists each type: VMware managers, wide area networks, VMware
Cloud and other cloud accounts, containers, firewalls, converged infrastructure, routers and switches, physical flow
collectors, log servers, DNS data, load balancers and CMDBs. Check the exact versions there.

## Bulk and Automation

- Bulk add or edit data sources from the UI, or with the Python SDK.
- The REST API manages data sources under `/api/ni/data-sources/...` (for example `/api/ni/data-sources/vcenters`).

## In VCF 9

In VMware Cloud Foundation 9 the product is called **VCF Operations for networks**.

---

## See also

- [Aria Operations for Networks — How It Works](../how-it-works/)
- [Aria Operations for Networks — Deploy](../../deploy/)
