---
tags:
  - vmware
  - aria
  - decision-tree
description: "Which VMware Aria product does what, what each one is called in VCF 9, and when support for version 8.18 ends."
---
# Aria Product Selection Decision Tree

<div class="kb-summary">
Which Aria product do you need, and what is it called in VCF 9?

*Applies to: VMware Aria 8.18 · VCF 9.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "What do you\nneed?" {shape: diamond}
o: "Operations"
l: "Logs"
a: "Automation"
q -> o: "graphs"
q -> l: "logs"
q -> a: "self-\nservice"
n: "Networks"
q -> n: "paths"
```

## Old and New Names

| You need | Aria name (8.x) | Older name | In VCF 9 |
|---|---|---|---|
| Graphs, alerts, capacity | [Aria Operations](../../virtualization/vmware/products/aria-operations/index.md) | vRealize Operations | VCF Operations |
| Collect and search logs | [Aria Operations for Logs](../../virtualization/vmware/products/aria-operations-for-logs/index.md) | vRealize Log Insight | VCF Operations for logs |
| Network paths and flows | [Aria Operations for Networks](../../virtualization/vmware/products/aria-operations-for-networks/index.md) | vRealize Network Insight | VCF Operations for networks |
| Users order VMs themselves | [Aria Automation](../../virtualization/vmware/products/aria-automation/index.md) | vRealize Automation | VCF Automation |
| Install and update these products | [Aria Suite Lifecycle](../../virtualization/vmware/products/aria-suite-lifecycle/index.md) | vRealize Suite Lifecycle Manager | Part of VCF Operations |

## New Today?

- **Plan with VCF 9,** not with Aria 8. General support for Aria Operations 8.18 ends on **11 October 2027** ([KB 422643](https://knowledge.broadcom.com/external/article/422643))
- **VCF Operations is required** in VCF 9. Automation is optional
- Start with Operations and Logs. Automation needs the most work, so begin only when somebody has time to look after it

## You Have Version 8?

1. Aria Suite Lifecycle has no version 9. In 9.0, the *fleet management* appliance takes over its work
2. **Update Operations first,** then Automation, Logs and Networks
3. The exact path depends on your versions: [upgrade to 9.0](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/deployment/upgrading-cloud-foundation/preparing-your-vcf-9-management-components/upgrading-management-components.html), [upgrade to 9.1](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-cloud-foundation.html)

## See also

- [Automation map](../interaction-map/automation.md)
- [Decision trees](index.md)
