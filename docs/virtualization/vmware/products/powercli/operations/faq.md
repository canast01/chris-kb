---
tags:
  - powercli
  - faq
  - operations
description: "Answers to common questions about VCF PowerCLI versions, security and scripts."
---
# VMware PowerCLI — Frequently Asked Questions

<div class="kb-summary">
Answers to common questions about VCF PowerCLI versions, security and scripts.

*Applies to: VCF PowerCLI 9.1*
</div>
![VMware PowerCLI — Frequently Asked Questions](../../../../../assets/virtualization-vmware-powercli-operations-faq.svg)

## General

**Q: Which version should I use?**
A: Use a version of `VCF.PowerCLI` that supports your products. These pages were checked
against the 9.1 guide. Check the
[compatibility matrix](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/vmware-powercli-compatibility-matrix.html) first.

**Q: How do I check my version?**
A: Run `Get-Module VCF.PowerCLI -ListAvailable`.

## Configuration

**Q: What happens if vCenter's certificate isn't valid?**
A: By default, PowerCLI **doesn't connect**. On Linux and macOS, only `Fail` and `Ignore`
are available. Don't use `Ignore` with real passwords. See
[certificate settings](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/configuring-vmware-vsphere-powercli/configuring-powercli-invalid-server-certificate-actions/configure-invalid-server-certificate-action.html).

**Q: Can I use more than one vCenter?**
A: Yes. Save each connection in its own variable, use `-NotDefault`, and add `-Server` to
**every command**. Otherwise, a command could run on the wrong vCenter.

**Q: Can I save my password with Export-Clixml?**
A: **Not on macOS or Linux**, because it isn't encrypted there. Use a vault. See
[saved passwords](../security/authentication.md#saved-passwords).

## Operations

**Q: Can I use PowerCLI to patch hosts?**
A: Follow the vSphere Lifecycle Manager guide for your version and cluster type. Don't use
a simple loop to patch every host. Check health, capacity and vSAN first, work on **one
host at a time**, and stop if there's an error.

**Q: How do I change several objects safely?**
A: Make an approved list of exact IDs. Preview the change, test one object, then work in
small groups. Check the results after each group.

## Troubleshooting

**Q: Why did a command return nothing?**
A: There may be no matches. It may also have failed, used the wrong vCenter, or not had
access. **Don't treat an empty result as healthy** until you've checked those.

**Q: How can I speed up a large report?**
A: Limit it to one vCenter, folder or cluster. `Get-View` can request just the properties you
need, but its filters use regular expressions. Check the results. See
[Get-View](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-vsphere-with-powercl/using-get-view.html).

## Backup and Recovery

**Q: Are CSV exports backups?**
A: **No.** They can't restore a VM or vCenter. See
[exports](backup-restore.md#restore-from-exports).

**Q: Can I use PowerCLI to recover a deleted VM?**
A: If the VM was only removed from inventory and its files are still there, you might be
able to register it again. Make sure **it isn't registered or running anywhere else**. If
its files were deleted, restore it from backup.

---

## See also

- [PowerCLI Operations](index.md)
- [PowerCLI Troubleshooting](../troubleshooting/index.md)
