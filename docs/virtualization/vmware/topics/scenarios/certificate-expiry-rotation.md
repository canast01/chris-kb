---
tags:
  - scenarios
  - vmware
description: "Certificates have expired or will soon: what breaks, the order to renew in, and which products need to trust the new certificate."
---
# Certificate Expiry and Rotation

<div class="kb-summary">
Certificates have expired, or will soon. Find all of them, renew in the right order, and repair the trust.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

**Renewing is the easy part. Trust is the hard part.** Each product that connects to vCenter has to accept the new certificate.

The steps are in the [Certificate Rotation Runbook](../../operations/runbooks/certificate-rotation.md). This page shows the whole picture.

```d2
direction: down

root: "VMCA root\nor your own CA"
vc: "vCenter\nMachine SSL and login (STS)"
esx: "ESXi hosts"
nsx: "NSX Manager\nhas its own certificates"
aria: "Aria products\nhave their own certificates"
bkp: "Backup and other tools"

root -> vc: signs
root -> esx: signs
nsx -> vc: "must trust"
aria -> vc: "must trust"
bkp -> vc: "must trust"
```

## What breaks?

| Expired | You see |
|---|---|
| vCenter Machine SSL | Browser warning. Other products can't connect |
| STS signing certificate | **Nobody can log in** to vCenter |
| Solution user certificates | vCenter services don't start or can't talk to each other |
| ESXi host | The host can't be connected again |
| NSX Manager | Browser warning, API connections fail |

## Step 1: Find the dates

vCenter: [use the runbook](../../operations/runbooks/certificate-rotation.md#step-1-check-the-dates). It also finds the STS certificate, which the command below **can't** see.

For every web address:

```bash
for h in <vcenter-fqdn> <nsx-manager-fqdn> <host-fqdn>; do
  printf '%-40s ' "$h"
  echo | openssl s_client -connect "$h:443" -servername "$h" 2>/dev/null | openssl x509 -noout -enddate
done
```

## Step 2: Plan the order

| Order | What | Why |
|---|---|---|
| 1 | Backup of vCenter | Your way back |
| 2 | Import a new CA root into all products, if the root changes | So they trust the new certificate from the first moment |
| 3 | vCenter | Everything connects to it |
| 4 | Products that connect to vCenter | Accept the new certificate there |
| 5 | ESXi hosts, if VMCA has a new root | They need new certificates from it |
| 6 | NSX and Aria | They have their own certificates, so they can also be done on another day |

**Usually you don't need a new root.** Renewing only the vCenter certificate changes much less. Never use `certificate-manager` option 8 just to renew one certificate: [what the options do](../../operations/runbooks/certificate-rotation.md#command-line).

## Step 3: Renew

=== "vCenter"

    [Runbook, step 2](../../operations/runbooks/certificate-rotation.md#step-2-renew)

=== "ESXi hosts"

    One host at a time, connected and **not** in maintenance mode: **Configure → System → Certificate → Manage with VMCA → Renew**.

    By default, vCenter also renews VMCA certificates of hosts that are about to expire, and when a host is connected again ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)). Hosts with a certificate from your own CA need a new import.

=== "NSX Manager"

    **System → Certificates**: create a request, import the signed certificate with **Service Certificate** switched **off**, then apply it to each manager node **and** to the cluster address ([KB 414001](https://knowledge.broadcom.com/external/article/414001)).

=== "Aria"

    Use Aria Suite Lifecycle if it manages the products: [Aria Suite Lifecycle](../../products/aria-suite-lifecycle/index.md).

## Step 4: Repair the trust

Test each connection, and accept the new certificate where asked:

- [ ] NSX: **System → Fabric → Compute Managers**
- [ ] Backup software
- [ ] Aria products and monitoring
- [ ] Storage plug-ins, SRM and vSphere Replication
- [ ] Your own scripts

## If nobody can log in

An expired STS certificate is the usual cause. Use Broadcom's vCert tool ([KB 385107](https://knowledge.broadcom.com/external/article/385107), [KB 318968](https://knowledge.broadcom.com/external/article/318968)). Check the [time](ntp-drift-sso-certificate.md) first: with a wrong clock, a good certificate looks expired.

## Verify

- [ ] All dates are new
- [ ] Login works, and all hosts are **Connected**
- [ ] Every connected product works
- [ ] The next renewal is in the calendar: [planning](../../operations/runbooks/certificate-renewal-planning.md)

## See also

- [Certificate Rotation Runbook](../../operations/runbooks/certificate-rotation.md)
- [Certificate chain](../../internals/certificate-chain/index.md)
- [Scenarios](index.md)
