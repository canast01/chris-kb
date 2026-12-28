---
tags:
  - operations
  - vmware
description: "How to renew vCenter and ESXi certificates, which certificate-manager option to use, and how to check the result."
---
# vCenter Certificate Rotation Runbook

<div class="kb-summary">
Renew vCenter and host certificates. vCenter services restart, so users are logged out. VMs keep running.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

q: "What do you\nneed to renew?" {shape: diamond}
m: "vCenter certificate\nsigned by VMCA"
c: "vCenter certificate\nfrom your own CA"
r: "VMCA root"
s: "Login (STS)\ncertificate"
h: "ESXi host"
m2: "vSphere Client: Renew\nor option 3"
c2: "Create a request, get it\nsigned, import it. Option 1"
r2: "Option 4\nReplaces everything"
s2: "STS Signing:\nRefresh"
h2: "Host: Certificate >\nManage with VMCA > Renew"

q -> m -> m2
q -> c -> c2
q -> r -> r2
q -> s -> s2
q -> h -> h2
```

## Before you begin

- **Plan first:** [Certificate Renewal Planning](certificate-renewal-planning.md)
- **Backup:** a new, checked [vCenter backup](vcenter-backup.md)
- **Access:** `administrator@vsphere.local` and the vCenter `root` password
- **Timing:** an approved change window
- **Host name:** it must match the certificate. If it doesn't, vCenter can become unstable

## Step 1: Check the dates

In the vSphere Client: **Administration → Certificates → Certificate Management**.

If you can't log in, connect to vCenter with SSH as `root` ([KB 343041](https://knowledge.broadcom.com/external/article/343041)):

```bash
for store in $(/usr/lib/vmware-vmafd/bin/vecs-cli store list | grep -v TRUSTED_ROOT_CRLS); do
  echo "[*] Store: $store"
  /usr/lib/vmware-vmafd/bin/vecs-cli entry list --store "$store" --text | grep -e Alias -e 'Not After'
done
```

This doesn't show the STS certificate. Broadcom's free [vCert tool](https://knowledge.broadcom.com/external/article/385107) checks all of them, and can also replace them.

Also check that the services run: [how](vcenter-outage.md#step-3-are-the-services-running).

## Step 2: Renew

### vCenter certificate signed by VMCA

1. Open **Certificate Management → Machine SSL**.
2. Select the certificate, then **Renew**.
3. Enter the number of days, confirm that you have a backup, and select **Renew**.
4. Refresh the browser.

### vCenter certificate from your own CA

1. In **Machine SSL**, select **Generate Certificate Signing Request (CSR)**.
2. Send the request to your CA. The certificate needs:
    - the vCenter host name in *SubjectAltName*
    - a key of 2048 to 8192 bits
    - PEM format, x509 version 3
    - the key usages *Digital Signature* and *Key Encipherment*
3. Get the signed certificate **and** the CA chain.
4. Import both in the same place.

### Command line

Use this when the vSphere Client doesn't work:

```bash
/usr/lib/vmware-vmca/bin/certificate-manager
```

| Option | What it does |
|---|---|
| 1 | Machine SSL from your own CA. First choice: create the request. Second choice: import |
| 2 | Makes VMCA use a signing certificate from your CA |
| **3** | Machine SSL, signed by VMCA |
| **4** | **New VMCA root, and replaces all certificates** |
| 5 / 6 | Solution users: from your CA / from VMCA |
| 7 | Undoes the last action. Only one step back |
| 8 | Resets **all** certificates. **Overwrites your own CA certificates** |

The tool stops and starts the services itself.

!!! danger "Options 4 and 8 change everything"
    After option 4 or 8, each connected product must trust the new root. With Enhanced Linked Mode, the other vCenters must restart too. Use option 8 only when support tells you to, or when several certificates have expired.

### Login (STS) certificate

From vSphere 8.0, vCenter renews it itself if VMCA created it. For others, open the **STS Signing** tab and select **Refresh with vCenter Certificate**. **Force Refresh** means that you must restart every linked vCenter.

If it has already expired and nobody can log in, use vCert ([KB 318968](https://knowledge.broadcom.com/external/article/318968)).

### ESXi host certificate

The host must be connected, and **not** in maintenance mode. Time and DNS must be right.

1. Select the host, then **Configure → System → Certificate**.
2. Select **Manage with VMCA → Renew**.

After a new VMCA root, use **Refresh CA Certificates** in the same menu. If you use your own CA for hosts, import the new certificate instead.

Source: "vSphere Certificate Management" in the [vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf).

## Step 3: Verify

```bash
echo | openssl s_client -connect <vcenter-fqdn>:443 -servername <vcenter-fqdn> 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates
```

- [ ] The dates are new, and the issuer is the one that you expect
- [ ] You can log in, and all hosts are **Connected**
- [ ] The connected products work: [test list](certificate-renewal-planning.md#step-5-renew-then-test)
- [ ] The certificate alarm is gone

## If something goes wrong

| Problem | Do this |
|---|---|
| Services don't start | Note the first service that fails, then see [vCenter Outage](vcenter-outage.md) |
| The new certificate is wrong | `certificate-manager` option 7, before you do anything else with the tool |
| A host is disconnected | Right-click it, then **Connection → Connect**. Enter the host's password if asked |
| Another product can't connect | Make it trust the new certificate in that product |
| The alarm stays | An old, expired certificate may still be in a store. Remove it only with the Broadcom article for that store |

## See also

- [Certificate chain](../../internals/certificate-chain/index.md)
- [vCenter security](../../products/vcenter/security/index.md)
- [Runbooks](index.md)
