---
description: "vSphere Supervisor 8.0 releases: vCenter 8.0 Update 3 versions, supported Kubernetes versions, VKS versions and the move to VCF 9, from Broadcom's release notes."
tags:
  - tanzu
  - vmware

---
# Tanzu — Release Notes

<div class="kb-summary">
vSphere Supervisor 8.0 releases follow vCenter 8.0 updates (latest in Broadcom's guide: 8.0 Update 3j, May 2026, with Supervisor Kubernetes 1.31 to 1.33 and VKS 3.5.1 embedded). From vSphere 9.0 the Supervisor is part of VCF and vSphere Foundation only.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Releases

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "8.0 U3\nJun 2024"
n_b: "8.0 U3e\nApr 2025"
n_c: "8.0 U3h\nDec 2025"
n_d: "8.0 U3j\nMay 2026"
n_e: "9.0: part\nof VCF"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

| vCenter release | Date | Notes from Broadcom's release notes |
|---|---|---|
| 8.0 Update 3j | 27 May 2026 | Supervisor Kubernetes 1.33.9, 1.32.9, 1.31.11; VKS 3.5.1 embedded; configurable FCD snapshot limit (up to 32) |
| 8.0 Update 3i | 24 Feb 2026 | Known issue: Supervisor stuck configuring after restore |
| 8.0 Update 3h | 15 Dec 2025 | Supervisor and VKS updates |
| 8.0 Update 3g | 29 Jul 2025 | Upgrade path from vCenter 7.0 Update 3v |
| 8.0 Update 3e | 10 Apr 2025 | TKG Service updates |
| 8.0 Update 3 | 25 Jun 2024 | TKG Service becomes a separate Supervisor Service; vSphere Namespaces 0.1.9 |

Source: [vSphere Supervisor 8.0 documentation (PDF)](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf).
VKS 3.4.0 and later have their own release notes in Broadcom's vSphere Supervisor Services and Standalone Components
documentation.
