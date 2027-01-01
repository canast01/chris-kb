---
description: "VCF 9.0 releases: 9.0, 9.0.1.0 and 9.0.2.0 dates and what changed from VCF 5.x, from Broadcom's release notes."
tags:
  - vcf
  - vmware

---
# VCF — Release Notes

<div class="kb-summary">
VMware Cloud Foundation 9.0 releases from Broadcom's release notes: 9.0 (17 June 2025), 9.0.1.0 (29 September 2025) and 9.0.2.0 (20 January 2026), plus patch and async releases; Broadcom has since released 9.1.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Releases

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Earlier versions of this page had an invented release table; it's been replaced.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "9.0\nJun 2025"
n_b: "9.0.1.0\nSep 2025"
n_c: "9.0.2.0\nJan 2026"
n_d: "9.1"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

| Release | Date | Notes |
|---|---|---|
| 9.0 | 17 Jun 2025 | Build 24755599; VCF Installer replaces Cloud Builder; ESX 9.0 and vCenter 9.0 |
| 9.0.1.0 | 29 Sep 2025 | Some NSX deployments outside VCF can be converged through the installer |
| 9.0.2.0 | 20 Jan 2026 | Later component patches (for example SDDC Manager 9.0.2.0100) |

You can deploy 9.0.2 directly without installing 9.0.0 or 9.0.1 first. The VCF Installer doesn't apply express patch
releases; apply those afterwards. Check Broadcom's release notes for 9.1 and later.

Source: [VMware Cloud Foundation 9.0 documentation (PDF)](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf).
