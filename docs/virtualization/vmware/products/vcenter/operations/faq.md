---
tags:
  - vcenter
  - faq
  - operations
description: "Common questions about VMware vCenter operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations section."
---
# VMware vCenter — Frequently Asked Questions

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*

<div class="kb-summary">
Common questions about VMware vCenter operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>

## General

**Q: What vCenter version is recommended for new deployments?**
A: For new deployments use vCenter 9.x (latest per [KB 326316](https://knowledge.broadcom.com/external/article/326316/vmware-vcenter-server-versions-and-build.html) on 2026-11-25: 9.1.2.0, released 2026-11-24, part of VCF/VVF 9). vCenter 8.0 U3 (latest patch 8.0 U3m, 8.0.3.01200) is supported until End of General Support on 2027-10-11 ([KB 459135](https://knowledge.broadcom.com/external/article/459135/end-of-general-support-for-vsphere-80.html)). Check: VCSA VAMI (https://vcenter:5480) → Summary → Version. vCenter must be at least equal to or newer than all managed ESXi hosts.

**Q: How do I check the current VMware vCenter version?**
A: `https://<vcenter>:5480 → Summary → Version`

## Configuration

**Q: What is the default SSO lockout policy and when should it change?**
A: Default SSO lockout is 5 failed attempts in 3 minutes, locked for 5 minutes. Align with your corporate password policy. Adjust via vCenter → Administration → Single Sign On → Configuration → Lockout Policy.

**Q: How do I enable vCenter HA for management plane redundancy?**
A: Select the vCenter Server, then **Configure → Settings → vCenter HA → Set Up vCenter HA** ([Broadcom's steps](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/vcenter-server-high-availability/configure-vcenter-ha-with-the-vsphere-client.html)). It needs a separate HA network between the active, passive and witness nodes. Failover is automatic, but vCenter is unavailable until its services start on the other node, so measure the time in a planned test.

## Operations

**Q: What is the correct upgrade order when upgrading vCenter and ESXi?**
A: Always upgrade vCenter before ESXi hosts. vCenter N supports ESXi N-2, but not the reverse. After upgrading vCenter, upgrade hosts via vLCM. Test a single host first. Upgrade clusters one at a time.

**Q: How do I renew the vCenter certificates?**
A: In the vSphere Client: *Administration → Certificates → Certificate Management*. If you can't log in any more, use the command line or Broadcom's tool vCert. See [Certificates and Encryption](../security/encryption.md).

## Troubleshooting

**Q: vCenter shows 'SSL certificate will expire in 30 days'. What does it mean?**
A: The machine SSL certificate (used for vCenter API/HTTPS) is nearing expiry. Renew it in the vSphere Client: *Administration → Certificates → Certificate Management → Machine SSL*. Take a backup first, and do it in a maintenance window, because services can restart.

**Q: vCenter is slow and the vSphere Client takes a long time to load — where do I start?**
A: SSH to VCSA and check `top` for CPU/memory. Check disk space: `df -h`. Review vpxd logs: `tail -f /var/log/vmware/vpxd/vpxd.log`. Check database health: `service-control --status vmware-vpostgres`. Large inventories may require VCSA large/xlarge sizing.

## Backup and Recovery

**Q: How often should I back up vCenter?**
A: Daily file-based backup via VCSA VAMI → Backup → Schedule. Remote SFTP/FTP/HTTP destination. Backup includes: database, config, and seat data. Test restore quarterly. Retain at least 7 daily backups.

**Q: Can I restore vCenter while VMs continue running on ESXi hosts?**
A: Yes — restore VCSA to a new appliance. VMs continue running on ESXi hosts independently. After restore, vCenter reconnects to ESXi hosts and discovers running VMs. Check vCenter HA config after restore if VCHA was in use.

## See Also

- [VMware vCenter Operations](index.md)
- [VMware vCenter Troubleshooting](../troubleshooting/index.md)
