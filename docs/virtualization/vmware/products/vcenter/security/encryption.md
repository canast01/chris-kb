---
tags:
  - security
  - vmware
  - vcenter
description: "Check and replace vCenter certificates, save the Native Key Provider and encrypt virtual machines."
---
# vCenter — Certificates and Encryption

<div class="kb-summary">
Check and renew the vCenter certificates, save the keys for encryption, and encrypt virtual machines.

*Applies to: vCenter 9.x (VCF/VVF 9) and vCenter 8.0 U3 (support ends 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

c: "Check the end dates"
b: "Back up vCenter"
r: "Renew one certificate"
t: "Test logins, hosts, backup"
c -> b -> r -> t
```

## Before you begin

- **Access:** *Administrator* in vCenter, and root on the appliance for the command line
- **Way back:** a new file-based backup, and a snapshot of the vCenter machine. Several vCenters in one login domain? Then take them of all, at the same time, switched off
- **Encryption:** the saved file of the key provider, and its password

## Which Certificates?

| Certificate | If it ends |
|---|---|
| **Machine SSL** | Browsers and other products refuse the connection |
| **STS signing** | **Nobody can log in,** and services stop |
| Solution users | The services of vCenter can't talk to each other |
| VMCA root | Everything that it signed becomes invalid, also on the hosts |

You find them in the vSphere Client: *Administration → Certificates → Certificate Management*. Check each month, and plan the change 60 days before the end. For the STS certificate, Broadcom says 6 months.

From another computer:

```bash
echo | openssl s_client -connect <vcenter>:443 -servername <vcenter> 2>/dev/null | openssl x509 -noout -subject -enddate
```

## Renew the Machine SSL Certificate

**In the vSphere Client:** *Certificate Management → Machine SSL → Actions → Renew*. The services restart, and you're logged out for some minutes.

**With your company's own certificate authority:**

1. Choose *Generate Certificate Signing Request*. The names must include the full name of the vCenter.
2. Let your certificate authority sign it.
3. Choose *Import and Replace Certificate*. You need the certificate and the whole chain up to the root.

**On the command line,** if the client doesn't work any more:

```bash
/usr/lib/vmware-vmca/bin/certificate-manager
```

| Option | What it does |
|---|---|
| 1 | Machine SSL with a certificate from your own authority. It also makes the request |
| 2 | Makes your own certificate the VMCA root, and replaces all others |
| 3 | Machine SSL with a new one from VMCA |
| 4 | New VMCA root, and replaces **all** certificates |
| 5 | Solution users with your own certificates |
| 6 | Solution users with new ones from VMCA |
| 7 | Goes back to the last state |
| 8 | Resets **all** certificates |

[Broadcom describes each option](https://knowledge.broadcom.com/external/article/318946). Take the smallest one that solves the problem.

## Renew the STS Certificate

**While you can still log in:** *Certificate Management → STS Signing Certificate → Actions → Refresh with vCenter certificate*.

**If it's already over,** use Broadcom's tool **vCert**. The older scripts `checksts` and `fixsts` are replaced by it.

1. Take a backup and a snapshot.
2. Download it from [KB 385107](https://knowledge.broadcom.com/external/article/385107), and copy it to the vCenter.
3. Start `./vCert.py`, and choose *3. Manage Certificates*, then *8. STS signing certificates*.
4. Restart the services when it asks.

Scheduled tasks that you made in vCenter may stop working. You then have to make them again.

## Test Afterwards

- [ ] The browser shows the new end date
- [ ] Logins work, for a domain user and for `administrator@vsphere.local`
- [ ] All hosts are connected
- [ ] Backup, NSX and monitoring still work. Many of them ask you to accept the new certificate

## Save the Native Key Provider

The Native Key Provider makes the keys for encrypted virtual machines, vTPM and vSAN encryption. **Without its key, the data is lost for good.**

- vCenter only lets you use it after the first backup: *vCenter → Configure → Security → Key Providers → Back up*
- It's one `.p12` file. Set a password, and keep file and password in two different places. Neither should be on the encrypted storage
- The file-based backup of vCenter contains it too. So protect that backup as well

To bring it back: *Key Providers → Restore*, choose the file, and enter the password. You don't need this after you restore vCenter from its file-based backup: the provider comes with it.

## Encrypt a Virtual Machine

1. Switch it off, and delete its snapshots.
2. *Edit Settings → VM Options → Encryption*, and choose the policy *VM Encryption Policy*.
3. For a big disk, this takes a while and needs free space.

See what's encrypted:

```powershell
Get-VM | Where-Object { $_.ExtensionData.Config.KeyId } |
    Select-Object Name, @{N='Provider'; E={$_.ExtensionData.Config.KeyId.ProviderId.Id}}
```

| | Encrypt the machine | Encrypt vSAN |
|---|---|---|
| Protects | Single machines, on any storage | All data on the vSAN disks |
| Deduplication and compression | Hardly work on the array | Still work |
| Good for | A few sensitive machines | A whole vSAN cluster |

## vSphere Trust Authority Is Gone

It was deprecated in vSphere 8.0 U3, and **vCenter 9.0 removed it**. If you use it, move your encrypted machines to another key provider before the upgrade. See the [vSphere 9.0 notes](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/release-notes/vmware-cloud-foundation-90-release-notes/platform-product-support-notes/product-support-notes-vsphere.html).

## See also

- [vCenter — Hardening](hardening.md)
- [vCenter — Backup & Restore](../operations/backup-restore.md)
- [vSAN — Encryption](../../vsan/security/encryption.md)
