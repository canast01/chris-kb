---
tags:
  - reference
  - vmware
description: "Example VM standard: templates, processor, memory, disks, network, VMware Tools and what to check before handover."
---
# VM Standard

<div class="kb-summary">
How to build a VM: start small, use the current virtual hardware, and give it an owner.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

!!! note "This is an example to adapt"
    Names, numbers and times here are **a starting point, not rules from Broadcom**. Change them to fit your organization, and write down who approved them. Facts from Broadcom have a link.

```d2
direction: down

a: "Request with owner,\nsize and end date"
b: "Create it from\na current template"
c: "Size: start small"
d: "Tags, backup,\nmonitoring"
e: "Owner tests it"

a -> b -> c -> d -> e
```

## Settings

| Setting | Example | Why |
|---|---|---|
| Source | A template that is updated every 3 months or less | No old security holes |
| Network card | **VMXNET3** | Best speed ([KB 321259](https://knowledge.broadcom.com/external/article/321259)) |
| Data disks | PVSCSI controller | Less load for busy disks |
| Firmware | EFI with Secure Boot | Safer start |
| VMware Tools | Installed and running | Clean shutdown, drivers, backup |
| Snapshots | None in daily use | [Snapshot standards](snapshot-standards.md) |

Change an E1000 card to VMXNET3 only in a planned change. **The guest sees a new network card**, and can lose its IP settings.

## Virtual hardware version

Use a version that **all your hosts support**, including those at the recovery site. **Version 21 needs ESXi 8.0 U2** ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)). On older hosts, the VM doesn't start.

Don't upgrade it on existing VMs without a reason. Take a backup first: **you can't simply go back.**

## Processor

- **Start small**, for example with 2. Add more when the numbers show that you need it
- Try to stay within **one processor socket** of the host
- No CPU limits: they make a VM slow, and are easily forgotten
- **CPU hot add: off**, unless the app needs it. On many VMs, it hides the processor layout of the host from the guest. That can slow down big VMs. Newer versions can handle it better ([KB 438023](https://knowledge.broadcom.com/external/article/438023))

## Memory

- What the app needs, plus some room
- No memory limits
- Reservations only for the few apps that need them. **They also use up HA capacity**

## Disks

| Type | Use it for |
|---|---|
| **Thin** | Most VMs. Watch the free space |
| **Thick, eager zeroed** | Apps whose vendor asks for it |

On vSAN and NFS, the storage policy or the array decides this.

## Before handover

- [ ] Name, DNS and tags are right
- [ ] The guest is up to date and protected
- [ ] VMware Tools runs
- [ ] No ISO file or USB device is connected. They can stop vMotion
- [ ] **The first backup worked**
- [ ] Monitoring and logs work
- [ ] The owner has tested it, and there's an end date or review date

## See also

- [Provision a new workload](../../topics/scenarios/provision-new-workload.md)
- [VM lifecycle](../../operations/runbooks/vm-lifecycle.md)
