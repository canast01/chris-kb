---
tags:
  - certifications
  - vmware
description: "vSphere 8 topics from the old exam VCP-DCV (2V0-21.23), each with a link to our page, plus five sample questions with explained answers."
---
# vSphere 8 Topics (VCP-DCV)

<div class="kb-summary">
The topics of the vSphere 8 exam, each with the page that explains it, and five questions to test yourself.

*Applies to: vSphere 8. Corrected on 2026-12-31*
</div>

!!! warning "This exam seems to have ended"
    People in [Broadcom's forum](https://community.broadcom.com/vci/discussion/exam-2v0-2123-retired) report December 15, 2025 as the last day of 2V0-21.23. We found no official notice. For the exams of today, see [Exam Tracking](../exam-tracking/index.md).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Basics"
b: "2. VCF and recovery"
c: "4. Install and set up"
e: "5. Speed and updates"
f: "6. Find the fault"
g: "7. Daily tasks"
a -> b -> c -> e -> f -> g
```

**How to use this page:** read the right side of each table. If you can't do it, open the page on the left.

| Old exam | |
|---|---|
| Code | 2V0-21.23 |
| Time | 135 minutes |
| To pass | 300 of 500. It's a scaled score: VMware doesn't say how many answers that is |

## Section 1: Basics

| Topic | You should be able to |
|---|---|
| [ESXi](../../../virtualization/vmware/products/esxi/architecture/index.md) | Name the hardware it needs, UEFI or BIOS, and what the VMkernel does |
| [vCenter](../../../virtualization/vmware/products/vcenter/architecture/how-it-works.md) | Explain the appliance, sign-in (SSO), linked mode, and the page on port 5480. The separate PSC is gone since version 7 |
| [Storage types](../../../virtualization/vmware/internals/vsphere-storage/index.md#protocols) | Compare NFS, iSCSI and Fibre Channel, and datastore clusters |
| [VAAI, VASA, SPBM](../../../virtualization/vmware/internals/vsphere-storage/index.md#the-array-helps-vaai) | Tell the three apart. See the note below |
| [RDM, SIOC, vVols](../../../virtualization/vmware/internals/vsphere-storage/index.md#a-whole-lun-for-one-machine-rdm) | Know what they are. vVols are deprecated, and version 9.0 removed SIOC. Learn them for the exam, but don't start new projects with them |
| [HA, DRS, FT](../../../virtualization/vmware/internals/cluster-services/index.md) | Explain admission control, load balancing, and the limits of FT |
| [Networks](../../../virtualization/vmware/internals/vsphere-networking/index.md) | Compare VSS and VDS, and explain VMkernel types, NIOC, private VLANs and several TCP/IP stacks |
| [Lifecycle Manager](../../../virtualization/vmware/internals/vsphere-lifecycle/index.md#vsphere-lifecycle-manager-vlcm) | Tell images from baselines, and explain Quick Boot |
| [vSAN](../../../virtualization/vmware/products/vsan/architecture/how-it-works.md) | Explain disk groups, fault domains and how many failures a policy allows |
| [Encryption](../../../virtualization/vmware/internals/vsphere-security/index.md#vm-encryption) | Explain VM encryption, key providers, Trust Authority and encrypted vMotion |
| [vTPM, UEFI, VBS](../../../virtualization/vmware/internals/vsphere-security/index.md#virtual-trusted-platform-module-vtpm) | Know what each one needs, and why Windows uses them |
| [Sign-in with another provider](../../../virtualization/vmware/internals/vsphere-security/index.md#identity-federation) | Explain federation with AD FS, Okta or Entra ID |
| [DPU](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0.html) | Explain that a smart network card takes work off the processor. No page here yet |
| [VMware Tools](../../../virtualization/vmware/products/vcenter/operations/virtual-machines.md) | Explain what it does, and how to update it |
| [Tanzu](../../../virtualization/vmware/products/tanzu/architecture/index.md) | Explain the Supervisor, namespaces and vSphere Pods |

!!! note "VAAI, VASA and SPBM"
    **VAAI** offloads storage operations (full copy, block zero, locking) to the array. **VASA** allows arrays to report their capabilities to vCenter for SPBM policy matching. **SPBM** is the policy layer that maps VM storage requirements to datastore capabilities — it is the link between VASA (what the array can do) and VM storage profiles (what the VM needs).

## Section 2: Products

| Topic | You should be able to |
|---|---|
| [VCF](../../../virtualization/vmware/products/vmware-cloud-foundation/architecture/index.md) | Explain how vSphere, vSAN and NSX work together |
| [Site Recovery Manager](../../../virtualization/vmware/products/srm/architecture/index.md) | Explain protection groups and recovery plans |
| [vSphere Replication](../../../virtualization/vmware/products/vsphere-replication/architecture/index.md) | Explain how it copies VMs, and what the RPO is |

!!! note "RTO and RPO"
    **RTO** (Recovery Time Objective) is how long recovery takes. **RPO** (Recovery Point Objective) is how much data loss is acceptable. vSphere Replication minimum RPO is **5 minutes**. Newer versions can go down to 1 minute with enhanced replication and the right license ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/configure-a-replication.html)). SRM orchestrates the failover — it does not replicate data itself. SRM can use vSphere Replication or array-based replication as the underlying data transport.

## Section 4: Install and Set Up

| Topic | You should be able to |
|---|---|
| [Sign-in (SSO)](../../../virtualization/vmware/products/vcenter/operations/procedures.md#sign-in-with-active-directory) | Add Active Directory, and manage users and groups |
| [Switches](../../../virtualization/vmware/internals/vsphere-networking/index.md#standard-switch-vss-vs-distributed-switch-vds) | Make both kinds, with teaming, port groups and VLANs |
| [Install vCenter](../../../virtualization/vmware/products/vcenter/deploy/index.md) | Explain stage 1 and stage 2, and choose the size |
| [HA and DRS](../../../virtualization/vmware/internals/cluster-services/index.md#vsphere-ha) | Choose admission control (percentage, slots, failover hosts), DRS levels and VM rules |
| [vCenter HA](../../../virtualization/vmware/internals/vcha-internals/index.md) | Explain active, passive and witness |
| [Content Library](../../../virtualization/vmware/internals/vsphere-lifecycle/index.md#content-library-for-vm-templates) | Tell local, published and subscribed apart, and deploy from a template |
| [Trust Authority](../../../virtualization/vmware/internals/vsphere-security/index.md#vsphere-trust-authority-vta) | Explain the trusted cluster and its key provider |
| [Certificates](../../../virtualization/vmware/internals/certificate-chain/index.md) | Explain VMCA, and replace the certificate of vCenter |
| [Images](../../../virtualization/vmware/internals/vsphere-lifecycle/index.md#cluster-images) | Make an image, check it, and remediate hosts |
| [Host Profiles](../../../virtualization/vmware/internals/vsphere-lifecycle/index.md#host-profiles) | Make one from a host and check others. Deprecated in version 9: new clusters use Configuration Profiles |
| [Secure Boot, Quick Boot](../../../virtualization/vmware/internals/vsphere-lifecycle/index.md#secure-boot-for-esxi) | Explain the chain of trust, and what Quick Boot needs |
| [Protect ESXi](../../../virtualization/vmware/products/esxi/operations/host-settings.md) | Use lockdown mode, firewall and time servers |
| [Install Tanzu](../../../virtualization/vmware/products/tanzu/deploy/index.md) | Turn on the Supervisor, and make a namespace |

## Section 5: Speed and Updates

| Topic | You should be able to |
|---|---|
| [Resource pools](../../../virtualization/vmware/internals/cluster-services/index.md#resource-pools-detailed-reference) | Explain shares, reservations, limits, and *expandable* |
| [NIOC and SIOC](../../../virtualization/vmware/internals/vsphere-networking/index.md#network-io-control-nioc) | Give traffic types their share when the line is full |
| [Performance charts](../../../virtualization/vmware/internals/vsphere-monitoring/index.md#which-numbers-are-bad) | Read CPU, memory, disk and network values |
| [Snapshots](../../../virtualization/vmware/products/vcenter/operations/virtual-machines.md) | Explain why old snapshots make a VM slow |
| [Updates](../../../virtualization/vmware/internals/vsphere-lifecycle/index.md#update-planner) | Plan a vCenter update, and update hosts one after the other |
| [Skyline](../../../virtualization/vmware/internals/vsphere-monitoring/index.md#skyline-has-ended) | Know that it has ended. Old questions may still ask about it |

## Section 6: Find the Fault

| Topic | You should be able to |
|---|---|
| [vCLS retreat mode](../../../virtualization/vmware/internals/vsphere-monitoring/index.md#the-small-vcls-machines) | Know when to use it, and that DRS stops meanwhile |
| [Log files](../../../virtualization/vmware/internals/vsphere-monitoring/index.md#which-log) | Say what is in vmkernel, hostd, vpxa, fdm and vpxd |
| [Logs for support](../../../virtualization/vmware/internals/vsphere-monitoring/index.md#logs-for-support) | Collect them with `vm-support`, and from vCenter |

## Section 7: Daily Tasks

| Topic | You should be able to |
|---|---|
| [Snapshots](../../../virtualization/vmware/products/vcenter/operations/virtual-machines.md) | Make, go back, delete and consolidate |
| [Move VMs](../../../virtualization/vmware/products/vcenter/operations/virtual-machines.md) | Use vMotion and Storage vMotion, and change VM hardware |
| [Datastores](../../../virtualization/vmware/internals/vsphere-storage/index.md#datastores) | Make and grow VMFS and NFS, and choose path settings |
| [DRS rules](../../../virtualization/vmware/internals/cluster-services/index.md#vsphere-drs) | Tell *must* rules from *should* rules |

## Learn These by Heart

- **Networking:** PVLAN types and their communication rules; NIOC traffic types; IP hash vs originating port ID; beacon probing requirements
- **Storage:** SPBM, VAAI vs VASA, SIOC, vVOLs, RDM types (physical vs virtual)
- **Cluster Services:** HA admission control types (percentage vs slot vs dedicated failover hosts); DRS automation levels; FT requirements (max vCPUs, no unsupported features)
- **Lifecycle:** Quick Boot requirements (supported server, no passthrough devices); image-based vs baseline mutual exclusivity; answer files for host profiles
- **Monitoring:** CPU Ready threshold; memory reclamation order (TPS → balloon → compress → swap); log file names and their contents; vCLS retreat mode impact
- **Security:** vTPM requirements; VM encryption key providers; vSphere Trust Authority topology

## Five Sample Questions

Think first, then tap to see the answer.

### Question 1

A vSphere administrator notices VMs are experiencing high CPU latency. `esxtop` shows `%RDY` of 25% for each vCPU on several VMs. What is the most likely cause?

- **A.** The host has insufficient physical RAM
- **B.** The VMs wait for physical cores, because too many vCPUs are active
- **C.** The storage array is experiencing high latency
- **D.** The vMotion network is saturated

??? success "Show the answer"
    **B.** `%RDY` is the share of time in which a vCPU was ready but got no physical core. Look closer above about 5% per vCPU. 25% is a clear sign of too many active vCPUs on the host. Too little memory (A) would show ballooning or swapping. Slow storage (C) would show in DAVG and KAVG. A full vMotion network (D) slows down migrations, not the processors. **Note:** the charts in vCenter show ready time in milliseconds. 1,000 ms in a 20-second interval is 5%.

### Question 2

An administrator wants to ensure that traffic from vSAN does not starve vMotion traffic during periods of peak storage I/O. The cluster uses a VDS. What should the administrator configure?

- **A.** Beacon probing on the VDS uplinks
- **B.** Network I/O Control (NIOC) with shares assigned to each system traffic type
- **C.** A separate VSS for vSAN traffic
- **D.** Route based on IP hash load balancing

??? success "Show the answer"
    **B.** NIOC is the correct mechanism to allocate bandwidth between competing traffic types (vSAN, vMotion, management, VM traffic) on shared uplinks. NIOC is a VDS feature that assigns relative shares and optional hard limits per system traffic type — ensuring that a surge in vSAN traffic cannot monopolize uplink capacity to the exclusion of vMotion. Beacon probing (A) is failover detection, not bandwidth management. Creating a separate VSS (C) would not solve the contention if both shares the same physical NICs. IP hash (D) is a load balancing policy that helps distribute traffic across uplinks but does not prioritize one traffic type over another.

### Question 3

An administrator needs to migrate a cluster from baseline-based (VUM) management to image-based management using vLCM. Which statement is correct about this migration?

- **A.** Baselines and image-based management can coexist on the same cluster after migration
- **B.** The migration removes all baseline associations from the cluster
- **C.** Image-based management is only available for clusters with fewer than 32 hosts
- **D.** Quick Boot is automatically enabled when switching to image-based management

??? success "Show the answer"
    **B.** When a cluster is switched to vLCM image-based management, all baseline associations are removed from that cluster — baselines and image-based management cannot coexist on the same cluster (eliminates A). There is no 32-host limit for image-based management (eliminates C). Quick Boot is not automatically enabled — it depends on hardware eligibility and must be verified separately (eliminates D). The key exam point is that image-based and baseline-based are mutually exclusive per cluster.

### Question 4

A vSphere Distributed Switch is configured with two port groups: PG-Web and PG-DB. The administrator enables Private VLANs. VMs in PG-Web must be able to communicate with each other and with the gateway firewall VM, but must NOT communicate with VMs in PG-DB. VMs in PG-DB must also reach each other. Which PVLAN types should be assigned?

- **A.** PG-Web: Isolated; PG-DB: Community; Firewall: Promiscuous
- **B.** PG-Web: Community; PG-DB: Isolated; Firewall: Promiscuous
- **C.** PG-Web: Promiscuous; PG-DB: Community; Firewall: Isolated
- **D.** PG-Web: Community; PG-DB: Community (different community); Firewall: Promiscuous

??? success "Show the answer"
    **D.** Community ports can communicate with each other (within the same community) and with promiscuous ports — but not with ports in a different community or isolated ports. By placing PG-Web and PG-DB in separate communities with the firewall VM on a promiscuous port: web VMs can reach each other (same community) and can reach the firewall (promiscuous), but cannot reach DB VMs (different community). Option B puts the DB VMs on Isolated ports. Then they can't reach each other. Option A does the same to the web VMs. Option C incorrectly places the gateway on an Isolated port, which would prevent it from reaching community ports.

### Question 5

An administrator enables vCLS retreat mode on a cluster. Which immediate impact should they expect?

- **A.** vSphere HA is completely disabled and VMs will not be restarted if a host fails
- **B.** DRS stops working, and HA may choose a less suitable host
- **C.** All vCLS agent VMs are migrated to a different cluster
- **D.** The cluster enters lockdown mode and prevents new VM deployments

??? success "Show the answer"
    **B.** Retreat mode removes the vCLS VMs. DRS needs them, so **DRS stops** until you turn retreat mode off, even if DRS is switched on. HA still restarts VMs after a host failure (so A is wrong), but without the advice of DRS it may pick a less suitable host. The vCLS VMs are removed, not moved (C). Lockdown mode has nothing to do with it (D). In vSphere 9, DRS and HA no longer need vCLS. Source: [Broadcom, retreat mode](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-resource-management-8-0/vsphere-cluster-services-vcls/putting-a-cluster-in-retreat-mode.html).

## See also

- [VMware exams of today](../exam-tracking/index.md)
- [Weak areas](../weak-areas/index.md)
