---
tags:
  - certifications
  - vmware
description: "VMware practice notes for VCF 9: which component fits which question, vSAN policies and hosts, and new product names."
---
# VMware Practice Notes

<div class="kb-summary">
From question to answer for VCF 9, plus the names that changed.

*Applies to: VMware certifications for VCF and vSphere Foundation 9.0, checked on 2026-12-31*
</div>

## From question to answer

| The question says | Answer |
|---|---|
| Install a new VCF 9 | VCF Installer |
| Licences, passwords, certificates, updates in one place | VCF Operations, fleet management |
| Bring an existing vCenter under VCF | Import it as a workload domain |
| Teams order their own VMs | VCF Automation |
| Kubernetes on ESX hosts | Supervisor, with vSphere Kubernetes Service (VKS) |
| Search the logs of all hosts | VCF Operations for Logs |
| See network flows between VMs | VCF Operations for Networks |
| Move many VMs between sites | HCX |
| One login for all parts | VCF Single Sign-On with Identity Broker |

## How VCF is built

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
f: "Fleet: VCF Operations\nand VCF Automation"
i: "Instance"
m: "Management domain\n(always the first)"
w: "Workload domains"
c: "Clusters of ESX hosts"
f -> i
i -> m
i -> w
w -> c
```

Each domain has its **own vCenter**. The management domain runs the tools, workload domains run your VMs.

## vSAN: how many hosts

| Policy | Can lose | OSA needs | ESA needs |
|---|---|---|---|
| RAID-1, FTT 1 | 1 host | 3 | 3 |
| RAID-5 | 1 host | 4 | 3 |
| RAID-6 | 2 hosts | 6 | 6 |

**One host more** than the minimum lets vSAN repair itself after a failure.

## New names

| Old | Now |
|---|---|
| ESXi | ESX |
| Aria Operations | VCF Operations |
| Aria Automation | VCF Automation |
| Aria Operations for Logs | VCF Operations for Logs |
| Tanzu Kubernetes Grid on vSphere | vSphere Kubernetes Service (VKS) |
| Cloud Builder | VCF Installer |

Sources: [Administrator](https://docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide), [VCF 9.0 documentation](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0.html), [VCF fleet and domains](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/design/vmware-cloud-foundation-concepts.html).

## See also

- [VMware products](../products/index.md)
- [VMware weak areas](../weak-areas/index.md)
