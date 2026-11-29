---
tags:
  - aws-evs
  - faq
  - operations
description: "Common questions about AWS Elastic VMware Service (EVS) operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations..."
---
# AWS Elastic VMware Service (EVS) — Frequently Asked Questions

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*

<div class="kb-summary">
Common questions about AWS Elastic VMware Service (EVS) operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>
![AWS Elastic VMware Service (EVS) — Frequently Asked Questions](../../../../assets/cloud-aws-evs-operations-faq.svg)

## General

**Q: How do I check which vSphere version is running on my EVS cluster?**
A: Check the host and cluster versions in the vSphere Client, or run `vim-cmd hostsvc/hostsummary` from an ESXi SSH session. `aws evs get-environment --environment-id <id> --query environment.vcfVersion` shows the VCF version the environment was created with (`VCF-5.2.1`, `VCF-5.2.2` or `SELF_DEPLOYED` for VCF 9.x).

**Q: How do I check the current AWS Elastic VMware Service (EVS) version?**
A: EVS itself has no version number; it is versioned by the VCF release it runs. Use `aws evs get-environment --environment-id <id> --query environment.vcfVersion`, and `aws evs get-versions` to list the VCF and ESX versions available in a Region ([Supported VCF versions](https://docs.aws.amazon.com/evs/latest/userguide/versions-provided.html)). For the ESX build on a host: `vim-cmd hostsvc/hostsummary | grep version`.

## Configuration

**Q: What is the default SDDC networking model for EVS and when should it change?**
A: EVS uses VMware NSX for overlay networking. The default uses GENEVE encapsulation (requires MTU 1600+). Change the uplink profile MTU if your physical network cannot support jumbo frames.

**Q: How do I enable stretched clusters across two AWS Availability Zones in EVS?**
A: You can't. An Amazon EVS environment runs in one Availability Zone, and all of its subnets, hosts and external storage must be in that zone ([Plan for resilience and recovery](https://docs.aws.amazon.com/evs/latest/userguide/plan-resilience.html)). For AZ-level protection, run a second environment in another AZ or Region and replicate with a DR tool.

## Operations

**Q: How do I upgrade the vSphere components in EVS without downtime?**
A: AWS manages the underlying EC2 bare-metal hardware and firmware; you patch and upgrade the VCF software. vSphere lifecycle upgrades follow the standard VMware vLCM process via the embedded vCenter; include the Amazon EVS custom add-on from the EVS add-on depot in the cluster image ([Update and upgrade](https://docs.aws.amazon.com/evs/latest/userguide/evs-lifecycle-mgmt.html)). Use Maintenance Mode per host; migrate VMs before patching.

**Q: What is the correct procedure to add a new host to an EVS cluster?**
A: For VCF 5.2.x: create DNS A and PTR records for the host, then in the Amazon EVS console open Environments → your environment → Hosts tab → Create host (or run `aws evs create-environment-host`), one host at a time. EVS creates the host; you then commission it and add it to the cluster in SDDC Manager ([Add a host (VCF 5.x)](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-create-host.html)). For VCF 9.x, see [Add a host (VCF 9.x)](https://docs.aws.amazon.com/evs/latest/userguide/host-add.html).

## Troubleshooting

**Q: vCenter shows 'Host not responding' for an EVS host. What does it mean?**
A: Check the host's EC2 status checks and AWS Health events; EVS hosts may be unreachable during AWS scheduled maintenance. If it persists, reach the host's DCUI through the EC2 serial console (the only local-console method EVS supports). Don't use the EC2 console to stop, start or terminate an EVS host — on hosts with local storage this loses the vSAN data; replace a failed host through EVS instead ([Troubleshoot hosts](https://docs.aws.amazon.com/evs/latest/userguide/troubleshoot-hosts.html)).

**Q: VM performance degraded in EVS — where do I start?**
A: Check vCenter performance charts for CPU ready, memory balloon, and storage latency. Review NSX flow logs for network saturation. vSAN on EVS uses the hosts' local NVMe instance store (not EBS); on diskless r7i hosts check the external datastore (for example FSx for NetApp ONTAP) performance.

## Backup and Recovery

**Q: How often should I back up EVS vCenter configuration?**
A: Enable file-based backup in VCSA (Administration → Backup) on a daily schedule. EVS vCenter is a standard VCSA — the same backup procedures apply. Store backups in an S3 bucket.

**Q: Can I restore a single VM from an EVS backup without restoring the entire vCenter?**
A: Yes — restore via your backup solution (for example Veeam; check that the product supports your VCF version — [Plan backup](https://docs.aws.amazon.com/evs/latest/userguide/plan-resilience.html)). vCenter itself can be restored from VCSA file-based backup independently of VM workloads.

## See Also

- [AWS Elastic VMware Service (EVS) Operations](index.md)
- [AWS Elastic VMware Service (EVS) Troubleshooting](../../troubleshooting/index.md)
