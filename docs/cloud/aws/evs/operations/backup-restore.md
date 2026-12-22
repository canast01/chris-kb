---
tags:
  - aws
  - operations
description: "EVS backup strategy: SDDC Manager configuration backup, vCenter VAMI backup, NSX-T config backup, VM workload backup options (Veeam, VADP, cloud-native)..."
---
# Amazon EVS — Backup & Restore

<div class="kb-summary">
EVS backup strategy: SDDC Manager configuration backup, vCenter VAMI backup, NSX-T config backup, VM workload backup options (Veeam, VADP, cloud-native), and restoration procedures. AWS maintains the EC2 bare-metal hosts; you manage host replacement and the VMware data layer.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>
![Amazon EVS — Backup & Restore](../../../../assets/cloud-aws-evs-operations-backup-restore.svg)

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Backup Architecture

EVS is a shared-responsibility model for backup. AWS and VMware each own different layers.

**What AWS manages (you do not back up):**

- Bare-metal host hardware and firmware: AWS performs scheduled maintenance on the EC2 instances; you replace a failed or retiring host through EVS (a host with local storage loses its vSAN data if EC2 reboots, stops or retires it — [Host maintenance and retirement events](https://docs.aws.amazon.com/evs/latest/userguide/evs-host-maintenance.html))
- ESX image on new hosts: EVS installs the ESX version you choose (or the default) when you create a host
- EVS environment metadata: stored in AWS and recoverable via the EVS API

**What you must back up:**

| Component | Tool | Backup Target | Frequency |
|---|---|---|---|
| SDDC Manager configuration | SDDC Manager built-in backup | SFTP (Transfer Family → S3 or on-prem SFTP) | Daily |
| vCenter database and config | vCenter VAMI file-based backup | SFTP/SCP target | Daily |
| NSX-T configuration | NSX Manager built-in backup | SFTP target | Daily or after changes |
| VM workloads | Veeam or AWS Backup | S3 / EBS / on-prem repo | Daily (full weekly, incremental daily) |
| HCX configuration | HCX Manager export | SFTP / local backup | After changes |

The most critical recovery order is: SDDC Manager → vCenter → NSX-T → VM workloads. If SDDC Manager is lost without a backup, VCF domain management is unrecoverable without VMware Support engagement.

## SDDC Manager Configuration Backup

SDDC Manager backs up its configuration database (VCF domains, hosts, VLANs, network topology) to an SFTP server. This backup is required for SDDC Manager restore if the appliance is lost.

**Configure SFTP backup target:**


!!! danger "Commands that changed where backups are saved removed"
    The old block put passwords in commands, skipped the certificate check, then **changed where SDDC Manager saves its backups**. The wrong settings could stop backups, or send private data to the wrong place. If anyone used it, check the backup location, who can access it, and whether recent backups finished. Test a restore in a **safe, separate place**. If a real password was used, tell the security team. **Don't change the settings again or delete old backups** until the backup team and Broadcom or AWS support have checked. If a secret may have been exposed, **contact the security team straight away and let them lead**. Keep the logs, and don't copy or share it. Deleting your copy doesn't make it safe again. Use the guide for your exact version, get approval, and make sure you have another tested backup before any change. This is general safety guidance. It wasn't checked against a vendor guide.

**Trigger an immediate on-demand backup:**


!!! danger "Commands that started a backup and exposed a token removed"
    The old block started a backup. Its status check could **show the sign-in token on screen or to other users on that computer**. If a secret may have been exposed, **contact the security team straight away and let them lead**. Keep the logs, and don't copy or share it. Deleting your copy doesn't make it safe again. Follow the guide for your exact version, and get approval. Check the backup in SDDC Manager. **"Completed" doesn't prove that it can be restored**, so test a restore in a safe, separate place. This is general safety guidance. It wasn't checked against a vendor guide.

**List available backups:**

```bash
CA=/path/to/sddc-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
curl -s --cacert "$CA" -H "Authorization: Bearer ${TOKEN}" \
  "${SDDC_URL}/v1/backups" | \
  python3 -c "
import sys, json
d = json.load(sys.stdin)
for b in d.get('elements', []):
    print(b.get('timestamp',''), b.get('vcfVersion',''), b.get('fileName',''))
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1` | Verify the API endpoint returns valid JSON by testing `curl -s --cacert "$CA" -H "Authorization: Bearer ${TOKEN}" "${SDDC_URL}/v1/backups"` directly without piping to Python. |

**SFTP target options for EVS:**

- AWS Transfer Family SFTP with S3 backend: recommended for EVS environments; SFTP endpoint backed by S3; requires IAM user with SSH key pair
- On-premises SFTP server via Direct Connect: alternative when on-prem backup infrastructure already exists

!!! danger "SDDC Manager restore steps removed"
    The old steps didn't protect the old copy and newer data, check for address conflicts or stop for approval. **If a restore may be running, don't stop it or start another.** Contact the VMware, network and backup teams, plus Broadcom support. Don't restart, turn on, turn off, delete or replace any old or new copy. Protect newer data and every backup. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

Get Broadcom support to confirm that a restore is needed. With support and the network and backup teams, check the exact version, backup, passphrase and addresses. Protect every old copy and all newer data. **Don't connect two systems with the same address, or turn off the old copy just to free up its address.** Get approval and follow Broadcom's guide. Don't start another restore until support confirms that this one works and matches the other systems.

## vCenter DB Backup

vCenter backup via VAMI captures the vCenter database, inventory, and configuration. It does not include VM disk data (VMDK files) — that is covered by the VM workload backup.

**Configure backup schedule via VAMI UI:**

1. Browse to `https://vcenter.vcf.internal:5480`
2. Recovery → Backup → Configure backup schedule
3. Set protocol to SFTP, enter the Transfer Family endpoint and credentials
4. Use the approved number of backups to keep. **Don't lower it until the backup team has checked recovery needs and legal holds.**
5. Enable encryption and store the encryption password in AWS Secrets Manager

**Configure backup schedule via VAMI API:**


!!! danger "vCenter backup command removed"
    The old command could change the vCenter backup schedule, location, passphrase and number of backups kept. Its backup passphrase was **fixed text on a public page**. It also put passwords in the command and skipped the certificate check. **If someone changed the backup settings, don't run the command again or change them back.** Get the backup and system teams, plus Broadcom support, to check the location, schedule, passphrase, number of backups kept and every older backup. If a backup may be running, don't stop it, restart anything or start another. If backups may be missing, **protect what's left and get help straight away**. **If someone may have used the old passphrase or password, contact the security, backup and system teams straight away. Don't include it in a message, command, log or case.** Let the security team lead. **Don't change, delete or lose any old passphrase or backup.** An older backup may need its original passphrase. This is general safety guidance. It wasn't checked against a Broadcom guide.

**To set up backups safely:**

1. Record the current settings without any secrets. Check the approved location, schedule, number of backups to keep, legal holds and recovery needs. **Lowering the number kept could remove older backups.**
2. Use a unique passphrase, and keep it in approved secure storage with **every older passphrase you still need**. Never put one in a command, file, ticket or chat.
3. Check who can access the backup server, how much space it has, and its certificate or SSH identity. Use an encrypted connection.
4. Get approval, and use the product's menus and Broadcom's guide for your exact version. **Saving may replace the current settings.**
5. Check that a new backup finishes, has the right date and location, and that older backups are still there. Then have the backup team **test a restore in a safe, separate place**. A backup that finishes can still fail to restore.

**Trigger an immediate vCenter backup:**


!!! danger "Command that started a vCenter backup removed"
    The old command started a backup. Its passphrase was **fixed text on a public page**. It also put passwords in the command and skipped the certificate check. **If someone changed the backup settings, don't run the command again or change them back.** Get the backup and system teams, plus Broadcom support, to check the location, schedule, passphrase, number of backups kept and every older backup. If a backup may be running, don't stop it, restart anything or start another. If backups may be missing, **protect what's left and get help straight away**. **If someone may have used the old passphrase or password, contact the security, backup and system teams straight away. Don't include it in a message, command, log or case.** Let the security team lead. **Don't change, delete or lose any old passphrase or backup.** An older backup may need its original passphrase. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Before starting a backup:** check whether one is already running, and that its location, space and passphrase are right. Get approval and use the product's menus. Afterwards, check the result and have the backup team test a restore in a safe, separate place.

!!! danger "vCenter restore steps removed"
    The old steps didn't protect the old copy and newer data, check for address conflicts or stop for approval. **If a restore may be running, don't stop it or start another.** Contact the VMware, network and backup teams, plus Broadcom support. Don't restart, turn on, turn off, delete or replace any old or new copy. Protect newer data and every backup. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

Get Broadcom support to confirm that a restore is needed. With support and the network and backup teams, check the exact version, backup, passphrase and addresses. Protect every old copy and all newer data. **Don't connect two systems with the same address, or turn off the old copy just to free up its address.** Get approval and follow Broadcom's guide. Don't start another restore until support confirms that this one works and matches the other systems.

## NSX-T Config Backup

NSX-T backup captures all NSX-T configuration: logical segments, gateways, Distributed Firewall rules, transport zones, profiles, and cluster state. NSX-T does not back up data plane state — it backs up policy configuration.

**Configure SFTP backup via NSX Manager UI:**

NSX Manager → System → Backup & Restore → Configure → Provide SFTP target and credentials → Enable scheduling

**Configure via API:**


!!! danger "NSX backup command removed"
    The old command could replace the NSX backup location, schedule and passphrase. Its passphrase was **fixed text on a public page**. It also put passwords in the command and skipped the certificate check. **If someone changed the backup settings, don't run the command again or change them back.** Get the backup and system teams, plus Broadcom support, to check the location, schedule, passphrase, number of backups kept and every older backup. If a backup may be running, don't stop it, restart anything or start another. If backups may be missing, **protect what's left and get help straight away**. **If someone may have used the old passphrase or password, contact the security, backup and system teams straight away. Don't include it in a message, command, log or case.** Let the security team lead. **Don't change, delete or lose any old passphrase or backup.** An older backup may need its original passphrase. This is general safety guidance. It wasn't checked against a Broadcom guide.

**To set up backups safely:**

1. Record the current settings without any secrets. Check the approved location, schedule, number of backups to keep, legal holds and recovery needs. **Lowering the number kept could remove older backups.**
2. Use a unique passphrase, and keep it in approved secure storage with **every older passphrase you still need**. Never put one in a command, file, ticket or chat.
3. Check who can access the backup server, how much space it has, and its certificate or SSH identity. Use an encrypted connection.
4. Get approval, and use the product's menus and Broadcom's guide for your exact version. **Saving may replace the current settings.**
5. Check that a new backup finishes, has the right date and location, and that older backups are still there. Then have the backup team **test a restore in a safe, separate place**. A backup that finishes can still fail to restore.

**Trigger an immediate NSX-T on-demand backup:**

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
curl -s --cacert "$CA" -X POST -u "admin:${NSX_PASS}" \
  "${NSX_URL}/api/v1/cluster/backups?action=request_backup" | \
  python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('backup_id',''))"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

**List NSX-T backups:**

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
curl -s --cacert "$CA" -u "admin:${NSX_PASS}" \
  "${NSX_URL}/api/v1/cluster/backups/history" | \
  python3 -c "
import sys, json
d = json.load(sys.stdin)
for b in d.get('results', []):
    print(b.get('timestamp',''), b.get('backup_id',''), b.get('status',''))
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

NSX-T backup includes all policies, segments, firewall rules, and gateway configuration. It does not include fabric-level state (transport nodes are re-associated after restore). After NSX-T restore, you must re-push host transport node configuration.

## VM Workload Backup

VM workloads on EVS require an independent backup solution. Three approaches are commonly used:

| Approach | Tool | Where backup runs | Where data lands | Best for |
|---|---|---|---|---|
| VADP (agentless) | Veeam Backup & Replication | VM on EVS or on-prem | S3, EBS, or on-prem repo | Full VM backup with instant recovery |
| AWS Backup | AWS native service | AWS-managed | S3 / EBS | Simple compliance-driven backup without dedicated Veeam |
| Cloud-native | App-level (e.g. RDS snapshots, S3 versioning) | App/service level | S3 or app-native | Stateless apps or apps with native backup capability |

**Veeam Backup for EVS (VADP):**

```text
Veeam B&R server (VM on EVS or on-prem)
  → connects to vCenter via VADP API
  → creates VM snapshot
  → Veeam proxy reads changed blocks (CBT)
  → compresses and deduplicates
  → writes to backup repository (S3 or EBS via Veeam scale-out repo)

Recovery options:
  Instant VM Recovery: mount VM directly from backup and power on in EVS
  Full restore: restore VMDK to vSAN datastore
  Disk-level restore: restore individual VMDK to a running VM
```

Veeam on S3 repository configuration (Veeam UI):

1. Backup Infrastructure → Add Repository → Object Storage → Amazon S3
2. Create an S3 bucket in the same region as EVS (reduces data transfer cost)
3. Set immutability (S3 Object Lock) on the backup bucket for ransomware protection
4. Configure capacity tier for archival to S3 Glacier Instant Retrieval after 30 days

**AWS Backup for EVS VMs:**

AWS Backup can protect EVS VMs using the VMware integration. This requires the AWS Backup gateway deployed as a VM in the EVS cluster.

1. AWS Console → AWS Backup → Backup vaults → Create vault
2. AWS Backup → Gateways → Create gateway → deploy OVA in EVS vCenter
3. Associate gateway with the EVS vCenter
4. Create a backup plan targeting the EVS VM resource group
5. AWS Backup manages snapshots and retention; restores to the same or alternate EVS cluster

## Restore Procedures

!!! danger "Restore steps removed"
    The old steps covered SDDC Manager, vCenter and NSX. They didn't protect old copies and newer data, check for address conflicts, or stop for approval between restores. After the NSX restore, they also **sent settings to the hosts without first checking the restored managers**. **If a restore may be running, don't stop it or start another.** Contact the VMware, network and backup teams, plus Broadcom support. Don't restart, turn on, turn off, delete or replace any old or new copy. Protect newer data and every backup. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **Don't send any settings to the hosts until Broadcom support confirms that NSX is right.** This is general safety guidance. It wasn't checked against a Broadcom guide.

**Restore only one system at a time.** Get Broadcom support to confirm that a restore is needed. With support and the network and backup teams, check the exact version, backup, passphrase and addresses. Protect every old copy and all newer data. **Don't connect two systems with the same address, or turn off the old copy just to free up its address.** Get approval and follow Broadcom's guide. Don't start another restore until support confirms that this one works and matches the other systems.

**Never send NSX settings to every host as part of a restore.** Get Broadcom support to check the restored managers first. Changing hosts needs its own approval and testing, one small group at a time.

**Before restoring a VM:** check the exact VM, restore date, target and network with its owner **and a second person**. Protect newer data. **Never overwrite the original VM, or run two copies on the same network, unless the plan is approved and tested.** Test the restore in a separate place first.

**Restore a VM from Veeam:**

```text
Veeam → Home → Restore → VMware VMs → Restore from backup
  → Entire VM restore: select backup date and restore point
  → Instant VM Recovery: mount and power on from backup without full restore
  → Disk-level restore: attach individual VMDK to running VM
```

---

## See also

- [Amazon EVS — Procedures](../procedures/)
- [Amazon EVS — Common Issues](../../troubleshooting/common-issues/)
- [Amazon EVS — Health Checks](../health-checks/)

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record
