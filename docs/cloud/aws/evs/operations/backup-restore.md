---
tags:
  - aws
  - operations
  - backup
  - vmware
description: "What to back up in Amazon EVS and how: SDDC Manager, vCenter, NSX and VMs, where to store it, and how to restore safely."
---
# Amazon EVS: Backup and Restore

<div class="kb-summary">
AWS doesn't back up anything inside EVS. vSAN copies protect you from a failed host, but not from deletion, ransomware or the loss of the zone.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

evs: "EVS (zone A)" {
  a: "vCenter, NSX,\nSDDC Manager"
  v: "VMs"
}
sftp: "SFTP server\noutside EVS"
bk: "Backup server"
s3: "S3 with\nObject Lock"
o: "Other Region\nor account"

evs.a -> sftp: "file backup, daily"
evs.v -> bk: "daily"
bk -> s3
sftp -> s3: "copy"
s3 -> o: "copy"
```

## Before you begin

- An SFTP server **outside** EVS that VCF can reach, with enough space
- The passphrase for the backup of SDDC Manager and NSX, kept in a vault outside EVS
- Backup software that supports your vSphere version

## What to back up

| What | How | How often |
|---|---|---|
| SDDC Manager | Built-in backup to SFTP | Daily |
| NSX Manager | Built-in backup to SFTP | Daily, better every hour |
| vCenter | Appliance page, port 5480 → Backup | Daily |
| Distributed switch | Export in the vSphere Client | After changes |
| HCX Manager | Appliance page → Backup | Daily during a migration |
| VMs | Backup software | Daily, important ones more often |
| Passphrases, licence keys, DNS list | Password safe **outside** EVS | After changes |

The SFTP server must not run inside the same EVS environment. If the environment is lost, the backup would be lost too. AWS Transfer Family with S3 is one way. An EC2 server in another zone is another.

## Set up the backup of the appliances

1. Create the SFTP target outside EVS, with its own account.
2. **SDDC Manager 5.2.x:** Administration → Backup. Enter server, fingerprint, folder and passphrase, then the schedule. It takes care of NSX Manager too.
3. **vCenter:** `https://<vcenter>:5480` → Backup → Configure. Turn on encryption.
4. **VCF 9.x:** set up the backups in VCF Operations.
5. Start one backup of each by hand, and look at the files on the server.
6. Save the passphrases outside EVS. **Without the passphrase, the backup is worthless.**

Take the backups of the three systems at about the same time. They refer to each other.

## Back up the VMs

| Tool | Note |
|---|---|
| Veeam and similar products | AWS names them for EVS. Check that your version supports your VCF version |
| AWS Backup | Supports vCenter 7.0 to 9.1 through a gateway VM. The pages of AWS don't name EVS, so ask AWS Support first |
| Backup in the application | For databases, additional to the VM backup |

Good settings:

- Store in S3 with **Object Lock**, best in a separate AWS account.
- Reach S3 through an [interface endpoint](../architecture/integrations.md#amazon-s3), so that the traffic doesn't cost NAT fees.
- Keep one copy in another Region, if the business needs it.
- Allow access to the backup server only from the administration network, with its own accounts. Not the ones from the domain.

## Restore a VM

1. Ask the owner: which VM, which date, and is anything newer still needed?
2. Restore to a **new name**, without a network connection.
3. Start it, and check it with the owner.
4. Turn off the old VM. Then connect the restored one to the network.
5. Delete the old VM only after some days.

If you suspect ransomware, call the security team first. Don't connect a restored VM before it's clean.

## Restore vCenter, NSX or SDDC Manager

This is rare, and a mistake makes it worse. Open a case with [support](../troubleshooting/escalation.md) **before** you start.

- Restore **one** system at a time, into the same version as the backup.
- The old one has to be off. Two systems with the same address damage each other.
- Everything that changed after the backup is missing: new hosts, segments, firewall rules. Make a list.
- For SDDC Manager in 5.2.x, use Broadcom's guide "Backup and Restore of VMware Cloud Foundation".

## If the zone is lost

EVS runs in one zone. If it fails, you need a second environment. This takes time: hosts, installation, routes. So decide before:

| Plan | Back in | Cost |
|---|---|---|
| Restore backups into a new environment | Days | Low |
| Small second environment with vSphere Replication, more hosts when needed | Hours | High |
| Restore the most important VMs as EC2 servers | Hours to a day | Low |

For the first plan, ask yourself: will AWS have free servers of this type when a whole zone is down? Only a reservation makes sure.

## Test it

| How often | Test |
|---|---|
| Monthly | Restore one file |
| Every quarter | Restore one VM and start it without a network |
| Yearly | Restore an important application, with its owner, and measure the time |

## Sources

- [Plan for resilience and recovery](https://docs.aws.amazon.com/evs/latest/userguide/plan-resilience.html)
- [VMware backups with AWS Backup](https://docs.aws.amazon.com/aws-backup/latest/devguide/backup-onprem-vmware.html)

## See also

- [AWS Backup](../../backup/aws-backup/index.md)
- [Procedures](procedures.md)
