---
tags:
  - certifications
  - vmware
description: "VMware certification review plan: ten weeks to the exam VCF 9.0 Administrator 2V0-17.25, following the sections of the official guide."
---
# VMware Certification Review Plan

<div class="kb-summary">
Ten weeks to VCF Administrator (2V0-17.25), in the order of the official guide.

*Applies to: VMware certifications for VCF and vSphere Foundation 9.0, checked on 2026-12-31*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Weeks 1-2:\nvCenter, ESX, VMs"
b: "Weeks 3-4:\nstorage and networks"
c: "Week 5:\nKubernetes"
d: "Weeks 6-7:\ndeploy and manage VCF"
e: "Weeks 8-9:\nOperations, Automation"
f: "Week 10:\nrepeat, then book"
a -> b -> c -> d -> e -> f
```

## Ten weeks

| Week | Guide | You can do | Our pages |
|---|---|---|---|
| 1 | 2.2 | Add a host, create a VM | [ESX](../../../virtualization/vmware/products/esxi/index.md) |
| 2 | 2.2 | Build a cluster with HA and DRS | [vCenter](../../../virtualization/vmware/products/vcenter/index.md) |
| 3 | 2.3 | Write a vSAN storage policy | [vSAN](../../../virtualization/vmware/products/vsan/index.md) |
| 4 | 2.4 | Connect two segments with a gateway | [NSX](../../../virtualization/vmware/products/nsx/index.md) |
| 5 | 2.5 | Explain Supervisor, namespace and cluster | [Kubernetes on vSphere](../../../virtualization/vmware/products/tanzu/index.md) |
| 6 | 4.1 | Draw fleet, instance and domains | [Cloud Foundation](../../../virtualization/vmware/products/vmware-cloud-foundation/index.md) |
| 7 | 4.2 | Change a password and a certificate | [Cloud Foundation](../../../virtualization/vmware/products/vmware-cloud-foundation/index.md) |
| 8 | 4.3 | Build a dashboard and an alert | [Operations](../../../virtualization/vmware/products/aria-operations/index.md) |
| 9 | 4.4 | Give a team its own organisation | [Automation](../../../virtualization/vmware/products/aria-automation/index.md) |
| 10 | All | Explain every line of the guide | [Weak areas](../weak-areas/index.md) |

The weeks are a suggestion. If you run vSphere every day, start with week 5.

## Where to practise

- **VMware Hands-on Labs:** ready labs in the browser, free with an account.
- **Your own lab:** a full VCF needs much memory. A small vSphere with NSX is enough for section 2.
- **Never practise on production.** Changing a password or certificate there can cut off hosts.

- [ ] Weeks 1 to 5 done without notes
- [ ] Every line in section 4 explained in your own words
- [ ] The exam code checked again before booking

Sources: [Administrator](https://docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide), [VCF 9.0 documentation](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0.html), [Hands-on Labs](https://labs.hol.vmware.com/).
