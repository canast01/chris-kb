---
tags:
  - reference
  - vmware
  - nsx
  - api
description: "Read-only NSX API calls for cluster, nodes, gateways, segments, firewall, alarms and certificates."
---
# NSX API Cheat Sheet

<div class="kb-summary">
Read NSX settings and state with the API. For commands that you type on a node, use the [NSX CLI cheat sheet](nsx-cli.md).

*Applies to: VMware NSX 4.2 and 9.x*
</div>

## Make a call

```bash
NSX=nsx.example.com
CA=/path/to/nsx-ca.pem   # the certificate authority that signed the NSX certificate

curl -sS --cacert "$CA" -u auditor "https://$NSX/api/v1/cluster/status" | jq .
```

`curl` asks for the password, so it doesn't end up in your history. An account with the **Auditor** role is enough for every call on this page.

## State

| Call | What it shows |
|---|---|
| `GET /api/v1/cluster/status` | Manager cluster |
| `GET /api/v1/transport-nodes/status` | Hosts and Edge nodes |
| `GET /api/v1/alarms` | Alarms |
| `GET /api/v1/trust-management/certificates` | Certificates and their end dates |

## Settings

| Call | What it shows |
|---|---|
| `GET /policy/api/v1/infra/tier-0s` | Tier-0 gateways |
| `GET /policy/api/v1/infra/tier-1s` | Tier-1 gateways |
| `GET /policy/api/v1/infra/segments` | Segments |
| `GET /policy/api/v1/infra/domains/default/groups` | Groups |
| `GET /policy/api/v1/infra/domains/default/security-policies` | Distributed firewall policies |
| `GET /policy/api/v1/infra/domains/default/gateway-policies` | Gateway firewall policies |

!!! warning "Long lists come in pages"
    If the answer has a `cursor`, there is more. Ask again with `?cursor=<value>` until there is no cursor. Otherwise a report can miss objects.

## In NSX Manager

| Page | Use |
|---|---|
| **System > Fabric** | Hosts, Edge nodes and Edge clusters |
| **Networking > Tier-0 Gateways** | Routing and BGP |
| **Security > Distributed Firewall** | Firewall rules |
| **Plan & Troubleshoot > Traffic Analysis** | Traceflow: follow one packet through the network |

## See also

- [Health checks](../../virtualization/vmware/products/nsx/operations/health-checks.md)
- [Scripts](../../virtualization/vmware/products/nsx/operations/scripts.md)
- [Procedures](../../virtualization/vmware/products/nsx/operations/procedures.md)
