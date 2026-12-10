---
description: "vSphere Supervisor known issues: Tiny control plane upgrades, vds-vsip module, builtin-generic-v3.3.0 in TMC and content library conflicts, from Broadcom's release notes."
tags:
  - troubleshooting
  - tanzu
  - vmware
  - known-issues

---
# Tanzu — Known Issues

<div class="kb-summary">
Documented vSphere Supervisor issues and workarounds from Broadcom's 8.0 release notes: Tiny control planes failing upgrades, hosts that can't load the vds-vsip module, a newer ClusterClass not supported in Tanzu Mission Control, and duplicate release images.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Issues

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system. Check the release notes for your exact vCenter version.

```mermaid
flowchart LR
    E["Error"] --> T["Find in table"] --> F["Workaround"] --> V["Verify"]
```

| Issue | Workaround |
|---|---|
| Upgrade from 7.0 Update 3o to 8.0 Update 3 fails with Tiny control plane VMs (pods OutOfCpu) | Scale the control plane to Small or larger before upgrading |
| ESXi hosts can't load the `vds-vsip` module after a Supervisor change | Reboot the affected hosts |
| ClusterClass `builtin-generic-v3.3.0` (VKS 3.3) rejected by Tanzu Mission Control | None listed; manage those clusters outside TMC |
| Cluster create denied because of duplicate release images | Add the `resolve-os-image` content-library annotation |
| Supervisor stuck configuring after restore (8.0 Update 3i notes) | Follow the release note's steps for the node bootstrap certificate |

---

## See also

- [VMware Tanzu — Common Issues](../common-issues/)
- [VMware NSX — Known Issues](../../nsx/troubleshooting/known-issues.md)
- [VMware vCenter — Known Issues](../../vcenter/troubleshooting/known-issues.md)
