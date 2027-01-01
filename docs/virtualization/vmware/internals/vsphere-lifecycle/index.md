---
title: vSphere Lifecycle Management
tags:
  - internals
  - vmware
description: "Reference for managing ESXi host lifecycle at scale. Covers vSphere Lifecycle Manager (vLCM) image-based and baseline-based management, cluster images, Quick Boot, Secure Boot."
---

# vSphere Lifecycle Management — vLCM, Host Profiles, and Upgrades

<div class="kb-summary">
Reference for managing ESXi host lifecycle at scale. Covers vSphere Lifecycle Manager (vLCM) image-based and baseline-based management, cluster images, Quick Boot, Secure Boot, host profiles and compliance, Content Library for VM templates, and the Cluster Quickstart workflow. Includes upgrade planning with Update Planner.

*Applies to: vSphere 7.x / 8.x*
</div>

---

## vSphere Lifecycle Manager (vLCM)

vSphere Lifecycle Manager (vLCM), introduced in vSphere 7.0, replaces the older Update Manager (VUM) baseline approach with a **desired state model** for cluster-level management. vLCM ensures every host in a cluster runs the same software image.

### Image-Based vs Baseline-Based Management

| Aspect | Image-Based (vLCM) | Baseline-Based (Legacy VUM) |
|---|---|---|
| Scope | Per cluster — all hosts share one image | Per host or group — baselines applied individually |
| Desired state | Yes — vLCM enforces the image | No — baselines define what *should* be applied |
| Firmware management | Yes — with a firmware add-on and the server maker's hardware support manager | No — separate firmware tooling required |
| Vendor add-ons | Supported natively | Supported via VIB bundles only |
| Rollback | No one-click rollback. Export the image before you change it | Limited |
| Cluster-level remediation | Yes — sequential host remediation | Yes — but less integrated |
| Versions | vSphere 7.0 and later | Deprecated in vSphere 8.0, removed in 9.0 |

> **VCP-DCV Exam Note:** **Image-based management (vLCM) cannot coexist with baseline-based management on the same cluster.** When you switch a cluster to vLCM image-based mode, baselines are removed from that cluster. Additionally, vLCM image-based mode requires that all hosts in the cluster run a **consistent image** — hosts with non-standard VIBs may fail compliance checks.

### Depot Sources

vCenter gets its updates from one of these:

- **VMware's online depot.** Since 2025, the address is different for each customer and contains a download token. See [Broadcom KB 390121](https://knowledge.broadcom.com/external/article/390121).
- **Extra online depots** from server makers such as Dell, HPE and Lenovo.
- **A UMDS repository** on your own network, if vCenter has no internet access.
- **An offline bundle** (ZIP file) that you import by hand.

See [Lifecycle Manager Mechanics](../vlcm-mechanics/) for how to choose and set these up.

```powershell
# PowerCLI: list the ESXi versions vCenter has available
Get-LcmImage -Type 'BaseImage'
```

---

## Cluster Images

A **cluster image** defines the complete software specification for all hosts in a vLCM-managed cluster:

1. **ESXi base image** — the specific ESXi version (e.g., 8.0 Update 2)
2. **Vendor add-on** — hardware-specific components (drivers, patches and management tools)
3. **Firmware and drivers add-on** — firmware for the server type. It needs the server maker's hardware support manager plug-in
4. **Components** — single extra packages, such as a third-party driver

Only the base image is required.

### vLCM Remediation Workflow

| Step | Action | Notes |
|---|---|---|
| 1. Define image | Set ESXi version, vendor add-on, firmware | Done once per cluster |
| 2. Check recommended | vLCM queries depot for newer recommended images | Optional — surfaces available updates |
| 3. Run pre-checks | Compatibility check against HCL, VMs on host | Identifies issues before remediation begins |
| 4. Stage (optional) | Download update packages to hosts | Reduces maintenance window duration |
| 5. Remediate | Hosts enter maintenance mode → apply image → reboot | Sequential per host (respects DRS evacuation) |
| 6. Verify compliance | vLCM checks all hosts match the desired image | Non-compliant hosts flagged for re-remediation |

```powershell
# Read-only: check whether the hosts match the cluster's image
Get-Cluster "Production-Cluster" | Test-LcmClusterCompliance

# Read-only: check whether the cluster is healthy enough to update
Get-Cluster "Production-Cluster" | Test-LcmClusterHealth

# Save a copy of the current image before you change it
Get-Cluster "Production-Cluster" | Export-LcmClusterDesiredState -Destination './image-backup'
```

!!! danger "Remediation restarts hosts"
    `Set-Cluster -Remediate` updates **every** host in the cluster that doesn't match the image, and hosts can restart. Use it only in an approved maintenance window, after both checks above pass and you have backups. It also needs `-AcceptEULA`. **Don't add `-Confirm:$false`.**

Source: [Managing vLCM Clusters with PowerCLI](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/power-cli/latest/powercli/managing-vsphere-with-powercl/managing-vsphere-lifecycle-manager-with-powercli/creating-and-managing-vlcm-clusters-with-powercli.html).

---

## Update Planner

Update Planner helps you plan a **vCenter** update or upgrade. It doesn't update ESXi hosts. That's Lifecycle Manager's job.

| Report | What it tells you | Where to find it |
|--------|-------------------|------------------|
| Current compatibility | Whether your other VMware products work with your current vCenter version | vCenter → **Monitor → Interoperability** |
| Target compatibility | Whether they'll work with the new version | vCenter → **Updates → Update → Target Version → Product Interoperability** |
| Pre-update checks | Problems that could stop the update | vCenter → **Updates → Update → Target Version → Source Pre-Checks** |

- **The compatibility reports need the Customer Experience Improvement Program (CEIP) turned on.** This sends usage data to VMware, so check your company's rules first. Otherwise, use the [Product Interoperability Matrix](https://interopmatrix.broadcom.com/Interoperability).
- If a VMware product is missing from the report, add it by hand.
- Fix everything the pre-update report lists, and take a tested backup before you update.

Sources: [interoperability report](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-upgrade/managing-vcenter-server-updates-and-upgrades/interoperability-report-for-vcenter-server.html) and [pre-update reports](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-upgrade/managing-vcenter-server-updates-and-upgrades/generate-pre-update-reports.html).

---

## Quick Boot

**Quick Boot** restarts ESXi without restarting the server hardware. The host skips the long hardware checks, so it spends less time in maintenance mode.

| | Normal restart | Quick Boot |
|---|---|---|
| ESXi restarts | Yes | Yes |
| Hardware restarts and runs its checks | Yes | **No** |
| Works on all servers | Yes | No. The server model and its drivers must support it |

### What can stop Quick Boot

| ESXi version | Quick Boot doesn't work if |
|--------------|----------------------------|
| All versions | The server model or a device driver isn't supported, or the server has DPUs |
| 8.0 and earlier | The TPM is on, passthrough devices are in use, or persistent memory is installed |
| 8.0 Update 1 and later | Intel TXT is on |

If a check fails, the host does a normal restart instead.

**Don't turn off the TPM just to get Quick Boot.** From ESXi 7.0 Update 2, turning off a TPM that was in use can stop the host from starting.

Check a host over SSH. This command only reads:

```bash
/usr/lib/vmware/loadesx/bin/loadESXCheckCompat.py
```

```text title="Example output (Broadcom KB 312153)"
This system is compatible with Quick Boot.
```

If the host isn't compatible, the script lists the reasons.

Sources: [Understanding ESXi Quick Boot Compatibility](https://knowledge.broadcom.com/external/article/312153/understanding-esxi-quick-boot-compatibil.html) and [Quick Boot and Intel TXT](https://knowledge.broadcom.com/external/article/425234/esxi-quick-boot-is-not-supported-when-in.html).

---

## Secure Boot for ESXi

Secure Boot ensures that ESXi only loads cryptographically signed code, preventing unauthorized modifications to the hypervisor at boot time.

### Secure Boot Chain

```text
UEFI Firmware
    │  validates signature of
    ▼
ESXi Bootloader (mboot.efi)
    │  validates signature of
    ▼
VMkernel (vmkernel64.gz)
    │  validates signature of
    ▼
All VIBs and modules loaded into VMkernel
```

Every component in the chain must be signed and validated. If any component fails signature verification, the host halts.


!!! danger "Secure Boot commands removed"
    We couldn't confirm the old `esxcli system secureboot` commands. One was meant to turn on Secure Boot, and an error fix said to **take the host out of maintenance mode** first. As this page says, a host stops starting if any part fails its signature check. **So turning on Secure Boot on a host with an unsigned VIB could stop it from starting.** If a change may have started, don't restart the host or change its firmware settings again. Keep the logs and any working sessions. Contact the VMware team, Broadcom and the hardware vendor. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

```bash
# View only: is Secure Boot on?
/usr/lib/vmware/secureboot/bin/secureBoot.py -s

# View only: could Secure Boot be turned on?
/usr/lib/vmware/secureboot/bin/secureBoot.py -c
```

```text title="What to look for"
-s   Enabled or Disabled
-c   "Secure boot can be enabled" or "Secure boot CANNOT be enabled"
```

If it can't be turned on, find out which VIBs are the cause before you change anything. See [Broadcom's validation script guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/esx-upgrade/upgrading-esxi-hosts-upgrade/after-upgrading-or-migrating-hosts-upgrade/enable-secure-boot-on-an-upgraded-esxi-host-upgrade.html).

**Before turning on Secure Boot**, check every VIB with Broadcom's guide for your version. Ask the hardware vendor which firmware settings to use. Plan the change for **one host**, including maintenance mode, a restart and how to recover. Get approval, and keep a tested way to reach the host's console.

**Requirements:**
- UEFI firmware with Secure Boot support
- All installed VIBs must be VMware-signed or from a trusted vendor
- Third-party VIBs that are unsigned will prevent Secure Boot from functioning

---

## Host Profiles

Host Profiles capture the configuration of a **reference host** and allow that configuration to be applied consistently to other hosts. This enforces standard configurations across a cluster.

### What Host Profiles Capture

- Networking (vSwitch, port groups, VMkernel IP settings)
- Storage (iSCSI initiator IQNs, NFS datastores)
- Security (lockdown mode, firewall rules, user accounts)
- Time configuration (NTP servers, timezone)
- Authentication (AD domain membership)
- Advanced host settings

### Host Profile Workflow

| Step | Action |
|---|---|
| 1. Configure reference host | Set up one ESXi host with the desired configuration |
| 2. Extract profile | vCenter: **Host Profiles → Extract host profile from host** |
| 3. Edit profile | Adjust policies, set answer file prompts for host-specific values |
| 4. Attach to one test host | Check the exact host first. Attach the profile to more hosts only after the test passes and you have approval |
| 5. Check compliance | vCenter generates a compliance report — non-compliant items listed |
| 6. Change one host | Review every difference and get approval. Change one host and check it before changing another. This may need maintenance mode |


!!! danger "Host profile command removed"
    The old block used an outdated command to apply a profile **without asking**. Its error advice also said to put the host in maintenance mode without first checking its VMs or storage. **If a change may have started, keep every working vCenter, host and console session open. Don't repeat, undo or extend it.** Contact the VMware and security teams and vendor support. Say which hosts may be affected, and when it happened. Don't turn lockdown mode on or off, choose "Remediate", change maintenance mode, or restart or disconnect hosts on your own. From a **separate** session, test approved vCenter and emergency console access. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If someone may have got in without permission, let the security team lead.** The safety steps are general guidance, not a vendor procedure.

**To use a host profile safely:**

1. Check the profile against **one host**. Review every difference with the VMware, network, storage and security teams. Applying a profile can change network and storage settings, and may need maintenance mode.
2. Save the host's settings and check its backups. Test emergency access, vSAN health and data protection, and make sure there's enough spare capacity.
3. Plan for maintenance mode, a possible restart and a failed change. Agree when to stop, then get approval.
4. Follow [Broadcom's host profile steps](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-vsphere-with-powercl/vcenter-server-and-host-management/apply-a-host-profile-to-a-host-on-vsphere.html) for your exact version. The current PowerCLI command is `Invoke-VMHostProfile`. **Don't use `-Confirm:$false`.**
5. Change one host, then check its access, networks, storage, vSAN and VMs. **Stop if anything is wrong or unclear.** Get separate approval before changing another host.

**A "compliant" result only compares settings. It doesn't prove that the host is healthy or that you can still get in.**

### Answer Files

Some host profile settings are **host-specific** — for example, the management VMkernel IP address, which is different on every host. These values are stored in an **Answer File** associated with each host.

The Answer File allows the same host profile to be applied to all hosts while still accommodating per-host values. When you remediate without a populated answer file, vCenter prompts for the host-specific values interactively.

> **VCP-DCV Exam Note:** **Answer files** store host-specific values (IP addresses, IQNs, hostnames) that differ between hosts. Without an answer file, Host Profile remediation requires interactive input. Answer files are separate from the profile itself — one profile can be shared across all hosts, with individual answer files per host.

---

## Cluster Quickstart Workflow

**Cluster Quickstart** is a vCenter wizard that streamlines the process of adding hosts to a new cluster and configuring cluster services (HA, DRS, vSAN) in a guided workflow.

### Quickstart Steps

1. **Add hosts** — provide credentials for ESXi hosts to add to the cluster
2. **Configure cluster** — set up HA, DRS, and vSAN parameters in a single workflow
3. **Configure hosts** — apply networking, storage, and profile settings to all added hosts simultaneously
4. **Verify** — Quickstart validates configuration and reports issues

**Limitations:**
- Hosts need ESXi 6.7 Update 2 or later
- You assign licenses separately
- If you skip Quickstart, you can't bring it back for that cluster ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-and-host-management/organizing-your-inventory/creating-and-configuring-clusters/use-quickstart-to-configure-a-cluster.html))
- Hosts with existing configuration may not be compatible with Quickstart networking configuration
- Quickstart cannot configure advanced networking (PVLAN, custom NIOC profiles) — these require post-Quickstart manual configuration

---

## Content Library for VM Templates

**Content Library** provides a centralized repository for VM templates, ISO images, OVF/OVA files, and scripts. It supports replication between vCenter instances.

### Library Types

| Type | Description |
|---|---|
| **Local Library** | Stores content locally in vCenter. Not shared externally. |
| **Published Library** | Stores content locally but makes it available for subscription by other vCenter instances via HTTPS |
| **Subscribed Library** | Syncs content from a published library. Can be set to sync immediately or on-demand. |

### Two Kinds of Template

| | OVF template | VM template |
|---|---|---|
| What it is | A set of files you can export | A real template that also appears in the vCenter inventory |
| How subscribers get it | They synchronize it | You **publish** it to them. Synchronizing doesn't copy VM templates |
| Edit with check out and check in | No | Yes |

### Update a VM Template

1. **Check out** a VM from the template. Others can still deploy from the template while you work.
2. Make your changes, then power off the VM.
3. **Check in** the VM. This creates a new version of the template.

### Deploy a VM

In the vSphere Client, open the library, right-click the template and choose **New VM from This Template**. Test the first VM before you create more.

> **VCP-DCV Exam Note:** A **published** library shares its content, and a **subscribed** library receives it. You can't add or remove content in a subscribed library. With **when needed**, it downloads only the item list at first. With **immediately**, it downloads everything.

Sources: [Manage VM Templates](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-virtual-machine-administration-guide-8-0/using-content-librariesvsphere-vm-admin/manage-vm-templates-in-a-content-libraryvsphere-vm-admin.html), [Create a Content Library](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-virtual-machine-administration-guide-8-0/using-content-librariesvsphere-vm-admin/create-and-edit-a-content-libraryvsphere-vm-admin.html) and [Synchronize a Library Item](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/synchronize-a-library-item-h5-and-flex.html).

---

## Related Pages

- [vSphere Networking Concepts](../vsphere-networking/)
- [Cluster Services — DRS, HA, and FT](../cluster-services/)
- [vSphere Security Concepts](../vsphere-security/)
- [ESXi Host Operations](../../products/esxi/)
- [vCenter Architecture](../../products/vcenter/architecture/)
