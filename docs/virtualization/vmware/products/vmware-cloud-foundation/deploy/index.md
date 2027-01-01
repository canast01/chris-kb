---
description: "Deploying VCF 9.0: host preparation, VCF Installer appliance, binaries, deployment wizard steps, JSON specs and post-deployment tasks, from Broadcom's documentation."
tags:
  - deployment
  - vcf
  - vmware
search:
  boost: 1.5

---
# VCF — Deploy

<div class="kb-summary">
Deploying VCF 9.0 with the VCF Installer, following Broadcom's guide: image ESX hosts, deploy the installer appliance (from the SDDC Manager OVA), download binaries, then run the deployment wizard for a new fleet or instance; finish with optional components such as VCF Identity Broker.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Earlier versions of this page described Cloud Builder and bring-up JSON from VCF 4.x and 5.x; VCF 9.0
replaces them with the VCF Installer.

- Fill in the Planning and Preparation Workbook and its prerequisite checklist.
- Install the ESX version from the release notes on every host (custom ISOs can be built with VCF PowerCLI or vSphere
  Lifecycle Manager). Stateless hosts aren't supported.
- Download the VCF Installer appliance, and the VCF Download Tool if the installer can't reach the online depot
  (dl.broadcom.com).
- The installer needs 4 vCPUs, 16 GB RAM and 914 GB storage, a static IP and FQDN, DNS and NTP.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Image ESX hosts"
n_b: "Deploy VCF Installer"
n_c: "Download binaries"
n_d: "Deployment wizard"
n_e: "Complete platform"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Steps

1. Deploy the installer appliance (shipped in the `VCF-SDDC-Manager-Appliance-9.x.x.ova`). If you deploy it on a host
   that will form the management domain, it switches to SDDC Manager mode after deployment.
2. Sign in at `https://<installer-fqdn>` as `admin@local` and download the binaries.
3. **Deployment Wizard > VMware Cloud Foundation**: choose what to deploy and any existing components, then enter the
   general settings, VCF Operations, VCF Automation (or skip it for later), vCenter, NSX Manager, storage, ESX hosts,
   networks, distributed switch and SDDC Manager details.
4. Or deploy from a JSON specification file instead of the wizard.
5. Afterwards, deploy optional components such as VCF Identity Broker, VCF Operations for logs and for networks.

## Verify

- The wizard completes, and the new instance appears in VCF Operations

---

## See also

- [VMware Cloud Foundation — How It Works](../architecture/how-it-works/)
- [VCF — Health Checks](../operations/health-checks/)
- [VCF Troubleshooting — Common Issues](../troubleshooting/common-issues/)
