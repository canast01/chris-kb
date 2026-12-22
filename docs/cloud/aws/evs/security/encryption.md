---
tags:
  - aws
  - security
  - encryption
  - vmware
description: "What Amazon EVS encrypts by itself and what you have to turn on: local disks, boot volumes, vSAN, vMotion, connections to the data center and secrets."
---
# Amazon EVS: Encryption

<div class="kb-summary">
The local disks are always encrypted. The traffic between the hosts isn't, unless you turn it on in VMware.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

dc: "Data center"
h1: "Host 1"
h2: "Host 2"
d: "Local disks"

dc -> h1: "your choice:\nVPN or MACsec"
h1 -> h2: "vSAN, vMotion:\nnot encrypted by default"
h1 -> d: "always encrypted"
```

## Before you begin

Ask first what your rules demand. "Encrypted disks" is already true. "Our own keys" or "all traffic encrypted" means work.

## What's already there

| Data | Encrypted? | Keys |
|---|---|---|
| Local NVMe disks | Yes, always, with AES-256 in hardware | AWS. You can't change them |
| Boot volume of ESX | **No**, and not possible. It has no data of your VMs | |
| External storage | Depends on the service. FSx: yes, with KMS | Yours, if you want |
| Secrets | Yes, with KMS | Yours, if you choose so at creation |
| Traffic between the hosts | **No**. The encryption of the Nitro network doesn't work for EVS hosts | |
| EVS commands and console | Yes, TLS | |

## Encrypt data with your own keys

You need a key provider in vCenter:

| Provider | Good for |
|---|---|
| Native Key Provider, built into vCenter | Simple start |
| External key server (KMIP) | When the keys have to stay outside |

**Back up the Native Key Provider first.** vCenter asks for it. Without this file and its password, encrypted data can be lost forever when vCenter is lost. Keep both outside EVS.

Then choose:

- **vSAN encryption at rest** for the whole cluster. With vSAN ESA, some versions allow this only when you create the cluster. Read Broadcom's guide for your version before you plan it.
- **VM encryption** for single VMs, with the storage policy "VM Encryption Policy". You can turn it on later, while the VM is off. Encrypted data can't be compressed well, so it needs more space.

If the external key server runs inside EVS on the encrypted storage, nothing starts after a power failure. Put it elsewhere.

## Encrypt the traffic

| Traffic | How |
|---|---|
| vSAN between hosts | Cluster → Configure → vSAN → Services → Data-in-transit encryption |
| vMotion | In the VM options: "Encrypted vMotion" = Required. The default is Opportunistic, which encrypts if both hosts can |
| Data center to AWS | VPN over Direct Connect with private addresses, or MACsec on the Direct Connect line |
| HCX | Encrypted by default over the internet |
| Between VMs | TLS in the application |

The encryption needs processor power. Measure an important application before and after.

## Certificates

After the installation, the appliances have their own certificates. Browsers show a warning, and people get used to clicking it away. So replace them:

- **VCF 5.2.x:** SDDC Manager → the workload domain → Certificates.
- **VCF 9.x:** in VCF Operations, under certificate management.

An **expired** certificate breaks the connection from EVS, and the status changes to `FAILED`. Put the end dates into your monitoring.

```bash
echo | openssl s_client -connect <vcenter>:443 -servername <vcenter> 2>/dev/null | openssl x509 -noout -subject -enddate
```

## Verify

- [ ] Backup of the key provider is outside EVS, and somebody has tested the password
- [ ] A test VM with the encryption policy starts, and can be restored from the backup
- [ ] vSAN shows data-in-transit encryption as on
- [ ] No certificate ends in the next 60 days

## Sources

- [Data protection for Amazon EVS](https://docs.aws.amazon.com/evs/latest/userguide/data-protection.html)
- [Troubleshoot status checks](https://docs.aws.amazon.com/evs/latest/userguide/troubleshoot-status-checks.html)

## See also

- [AWS encryption](../../security/encryption/index.md)
- [vSAN](../../../../virtualization/vmware/products/vsan/index.md)
