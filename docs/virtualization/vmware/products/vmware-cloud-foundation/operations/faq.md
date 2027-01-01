---
description: "VCF 9.0 FAQ: VCF Installer, SDDC Manager role, upgrade order, backups, Identity Broker and licensing, from Broadcom's documentation."
tags:
  - vcf
  - faq
  - operations

---
# VCF — FAQ

<div class="kb-summary">
Answers to common VMware Cloud Foundation 9.0 questions from Broadcom's documentation: Cloud Builder, SDDC Manager, upgrade order, backups, vIDM and licensing.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## General

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_q: "Question"
n_f: "This FAQ"
n_g: "Broadcom documentation"
n_q -> n_f
n_f -> n_g
```

### What replaced Cloud Builder?

The VCF Installer, shipped in the same OVA as SDDC Manager.

### Is SDDC Manager gone?

No. It still runs in each VCF Instance for ESX, vCenter and NSX lifecycle, workload domains, certificates and
passwords, but most tasks are started from VCF Operations.

### Where are licences managed?

In VCF Operations, and across instances in the VCF Business Services console (vcf.broadcom.com).

## Operations

### What order do upgrades follow?

VCF Operations, fleet management and the collector on 9 first; then SDDC Manager, NSX, vCenter and ESX hosts.

### Can VMware Identity Manager be upgraded?

No. Deploy VCF Identity Broker; keep vIDM while VCF Automation 9.0 still depends on it.

### Where should backups go?

An external SFTP server; SDDC Manager file-based restores require it.
