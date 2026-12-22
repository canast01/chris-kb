---
tags:
  - aws
  - operations
  - faq
  - vmware
description: "Questions and answers about Amazon EVS: versions, upgrades, zones, hosts, storage, backup, licences and support."
---
# Amazon EVS: Questions

<div class="kb-summary">
Short answers to questions that come up again and again.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

q: "Question"
a: "Hardware,\nEVS, network"
b: "VCF software"
c: "Licence keys"

q -> a: "AWS"
q -> b: "AWS or Broadcom"
q -> c: "Broadcom"
```

## General

### Is this the same as VMware Cloud on AWS?

No. VMware Cloud on AWS is run by Broadcom, which also does the upgrades. EVS runs in **your** account and VPC, and you do the upgrades.

### Which version do I have?

`aws evs get-environment --environment-id <env-id> --query environment.vcfVersion` shows the version **at creation**. After an upgrade, look in SDDC Manager or VCF Operations. For VCF 9.x, the command only says `SELF_DEPLOYED`.

### Can I use it for only a few VMs?

You can, but it's expensive. You need several whole servers. For a few VMs, EC2 usually costs much less.

## Setup

### Can I change the VLAN subnets later?

No. You need a new environment.

### Can a cluster span two zones?

No. Use a second environment, and copy the VMs with vSphere Replication or backups.

### Can I put VMs directly into a VLAN subnet?

No. VMs belong on NSX segments.

### Can I mix server types?

Not in one cluster.

## Operation

### Who replaces a broken host?

You do. AWS informs you about planned maintenance. See [Replace a host](procedures.md#replace-a-host).

### Can I reboot a host in the EC2 console?

No. The vSAN data on it would be lost. Use maintenance mode and restart in the vSphere Client. A restart of ESX there keeps the disks.

### Can I turn the hosts off at night to save money?

No. Stopping them deletes the vSAN data. Use Savings Plans or reservations for lower prices.

### Do security groups protect vCenter?

No. In the VLAN subnets, only network ACLs work. For VMs, use the NSX firewall.

### How do I get upgrades without downtime for the VMs?

With enough free hosts, vMotion moves the VMs while ESX is updated. For NSX Edge nodes, expect a short break.

## Storage and backup

### What happens to my data if a host fails?

vSAN has copies on other hosts and starts to rebuild after about an hour, if there's enough space and another host.

### Does AWS back up my VMs?

No. See [Backup and restore](backup-restore.md).

### Can I add storage without adding a host?

Yes, with FSx for NetApp ONTAP or another supported external storage. See [Integrations](../architecture/integrations.md#external-storage).

## Costs and support

### What do I pay for?

The EC2 servers, by the hour or with a longer contract. On top come the VCF subscription from Broadcom, NAT gateway, Route Server, transit gateway, external storage and the support plan.

### Who do I call?

AWS Support for everything. For VCF questions you can also call Broadcom, and for licence keys only Broadcom. See [Escalation](../troubleshooting/escalation.md).

## Sources

- [What is Amazon EVS?](https://docs.aws.amazon.com/evs/latest/userguide/what-is-evs.html)
- [Supported network configurations](https://docs.aws.amazon.com/evs/latest/userguide/plan-network-supported.html)
- [Get help from AWS Support and Broadcom](https://docs.aws.amazon.com/evs/latest/userguide/get-help.html)
