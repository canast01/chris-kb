---
tags:
  - reference
description: "Inventory template for VMware certificates: product, host name, type, issuer, expiry date and owner."
---
# VMware Certificate Inventory

<div class="kb-summary">
Inventory template for VMware certificates: product, host name, type, issuer, expiry date and owner.

*Applies to: vSphere 7.x / 8.x*
</div>

| Product | FQDN | Certificate Type | Issuer | Expiration | Owner | Last Renewed | Next Review |
|---|---|---|---|---|---|---|---|
| vCenter | vcenter.domain.local | Machine SSL | VMCA | YYYY-MM-DD | infra-team | YYYY-MM-DD | YYYY-MM-DD |
| vCenter | vcenter.domain.local | STS | Self-signed | YYYY-MM-DD | infra-team | YYYY-MM-DD | YYYY-MM-DD |
| NSX Manager | nsx.domain.local | API/UI | Custom CA | YYYY-MM-DD | infra-team | YYYY-MM-DD | YYYY-MM-DD |
| Aria Operations | aria-ops.domain.local | Endpoint | Custom CA | YYYY-MM-DD | infra-team | YYYY-MM-DD | YYYY-MM-DD |
| Aria Logs | aria-logs.domain.local | Endpoint | Custom CA | YYYY-MM-DD | infra-team | YYYY-MM-DD | YYYY-MM-DD |
| VxRail Manager | vxrail.domain.local | UI/API | Self-signed | YYYY-MM-DD | infra-team | YYYY-MM-DD | YYYY-MM-DD |

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Find all\ncertificates"
b: "Write down owner\nand end date"
c: "Ends soon?"
d: "Renew it"
e: "Check again\nnext month"
a -> b -> c
c -> d: "yes"
c -> e: "no"
```

## Replacement Method Notes

- **VMCA-issued** — replace via vSphere Client or VAMI
- **Custom CA** — generate CSR, submit to CA, import signed cert
- **Self-signed** — replace via product UI or CLI

## Tracking Notes

- Review all expiration dates monthly
- Flag anything expiring within 60 days
