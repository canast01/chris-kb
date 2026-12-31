---
tags:
  - upgrade
  - vmware
  - reference
description: "Plan a VMware upgrade: pick the target version, check the path, set the order, time, people and stop points."
---
# VMware — Upgrade Planning

<div class="kb-summary">
What to decide before you ask for a maintenance window.

*Applies to: vSphere 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "What runs today?"
b: "Which target?"
c: "Does everything\nsupport it?" {shape: diamond}
d: "Fix or replace\nthat part first"
e: "Order, time,\nway back"
f: "Test, then\nproduction"
a -> b -> c
c -> d: "no"
d -> c
c -> e: "yes"
e -> f
```

## 1. What runs today?

Write down version **and build** of vCenter, ESX, vSAN, NSX, VCF, backup, monitoring, storage plug-ins and firmware. The [inventory scripts](../inventory/host-inventory.md) help.

## 2. Which target?

- Check the support dates in [Lifecycle](../lifecycle/index.md)
- **There's no direct way from vSphere 7 to 9.** Go to 8 first. vCenter 9 can't manage ESX 7 hosts
- A newer build number isn't always enough. A late patch of version 8 can be **newer** than the first builds of 9, and then that path is blocked. Check your exact build
- Is your license valid for the target?

## 3. Does everything support it?

See [Compatibility Review](compatibility-review.md). **One product that doesn't support the target stops the whole plan.** It's cheaper to know that now.

## 4. Order

See [the whole platform](vmware-platform-upgrade.md). The short version: vCenter always comes before the ESX hosts.

## 5. Time

- Measure in a test system, and then add time for problems
- Hosts: time for one host × number of hosts. vSAN needs extra time after each host
- Set a **stop time**: if you aren't at step X by then, you go back. Decide it now, and not at 3 o'clock at night

## 6. People

| Who | For what |
|---|---|
| Platform team | Does the work |
| Network, storage and backup teams | Can be reached during the work |
| App owners | Test their apps after it |
| One person who decides | Go on, or go back |
| Vendor support | You know how to open a case, and your contract is valid |

## Ready?

- [ ] Every part has a supported path to the target
- [ ] The way back is written for each step
- [ ] It worked in a test system, or on the least important cluster
- [ ] The window, the stop time and the person who decides are agreed

Nothing here was run on a production system.

Sources: [Interoperability Matrix](https://interopmatrix.broadcom.com/),
[vSphere 8 to 9.1](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-your-vsphere-foundation-to-9-1/upgrade-to-91-from-vsphere-8-and-aria-8-environments%281%29.html),
[VCF 9.1: plan the upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-cloud-foundation/upgrade-the-management-domain-to-vmware-cloud-foundation-5-2/plan-an-upgrade.html),
[NSX 4.2 upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/upgrade-guide/upgrading-nsxt.html)
