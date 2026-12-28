---
tags:
  - operations
description: "Plan a VMware certificate renewal: which certificate, who uses it, when it expires and what to test."
---
# VMware Certificate Renewal Planning

<div class="kb-summary">
Plan here first. Then do the work with the [Certificate Rotation Runbook](certificate-rotation.md).

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: right

a: "1. Which certificate?\nWhen does it expire?"
b: "2. Who signs it?\nVMCA or your own CA"
c: "3. What connects to it?"
d: "4. Backup and\nchange window"
e: "5. Renew"
f: "6. Test every\nconnection"

a -> b -> c -> d -> e -> f
```

## Before you begin

- **Access:** `administrator@vsphere.local` and the vCenter `root` password
- **Start early.** A certificate from your own CA can take days to get approved
- **If a certificate has already expired,** treat it as an incident: see [vCenter Outage](vcenter-outage.md)

## Step 1: Find the certificate

| Certificate | Used for | Who warns you |
|---|---|---|
| Machine SSL | Every connection to vCenter | vCenter alarm, 30 days before the end by default |
| VMCA root | Signs the other certificates. Lasts 10 years by default | vCenter alarm |
| Solution users | vCenter services log in with them | vCenter alarm |
| STS signing | Login tokens | vCenter alarm, from 90 days before |
| ESXi host | Connection from vCenter to the host | Yellow alarm below 8 months, red below 2 months |

To get the 30-day warning earlier: select vCenter, then **Configure → Advanced Settings**, and raise `vpxd.cert.threshold`.

Source: the [vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf). NSX, Aria, VxRail and backup products have their own certificates. Check them in each product.

## Step 2: Write down the current state

- Name, subject, alternative names (SAN), issuer, serial number and end date
- Is it signed by **VMCA**, or by **your own CA**? Renew it the same way
- The full host name. It must match the name in the certificate

## Step 3: Find everything that connects

Products that remember the old certificate stop working until they trust the new one.

- [ ] Backup software
- [ ] Monitoring and logging (Aria Operations, Aria Operations for Logs)
- [ ] NSX, Site Recovery Manager, vSphere Replication
- [ ] VxRail Manager or SDDC Manager
- [ ] Horizon, automation tools and scripts
- [ ] Other vCenters in Enhanced Linked Mode

On VxRail and Cloud Foundation, use that product's own certificate procedure. Ask support if you aren't sure.

## Step 4: Plan the change

- [ ] A new [vCenter backup](vcenter-backup.md), checked
- [ ] An approved window. vCenter services restart, and users are logged out
- [ ] The owner of each connected product is ready to test
- [ ] A way back: which backup, and who decides

## Step 5: Renew, then test

Follow [Certificate Rotation](certificate-rotation.md). Afterwards:

- [ ] The browser shows the new end date, with no warning
- [ ] Local and domain accounts can log in
- [ ] All hosts are **Connected**
- [ ] Every product from step 3 works, with a real test such as one backup job
- [ ] The new end date is in the [certificate inventory](../../reference/inventory/certificate-inventory.md), with a reminder

## See also

- [Certificate Rotation Runbook](certificate-rotation.md)
- [Scenario: certificate expiry and rotation](../../topics/scenarios/certificate-expiry-rotation.md)
- [Certificate quick reference](../../reference/quick-reference/certificate-quick-reference.md)
