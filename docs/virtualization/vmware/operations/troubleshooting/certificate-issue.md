---
tags:
  - operations
  - troubleshooting
search:
  boost: 1.5
description: "A certificate has expired, nobody can log in, or a product no longer trusts vCenter after a renewal."
---
# Certificate Issues

<div class="kb-summary">
A certificate has expired, or a product no longer trusts vCenter. Find which one, and repair it.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Certificate error"
b: "Is the clock right?" {shape: diamond}
c: "Repair the time"
d: "Expired?" {shape: diamond}
e: "Renew it"
f: "Renewed a short\ntime ago?" {shape: diamond}
g: "Other products must\naccept the new one"
h: "Browser doesn't\nknow the CA"

a -> b
b -> c: no
b -> d: yes
d -> e: yes
d -> f: no
f -> g: yes
f -> h: no
```

## Before you begin

- **Access:** `root` on the vCenter appliance
- **Way back:** a new vCenter backup, or a **powered-off** snapshot. With Enhanced Linked Mode, do this for **all** linked vCenters at the same time
- **Check the time.** With a wrong clock, a good certificate looks expired: [Time problems](../../topics/scenarios/ntp-drift-sso-certificate.md)

## Which certificate is it?

```bash
echo | openssl s_client -connect <vcenter-fqdn>:443 -servername <vcenter-fqdn> 2>/dev/null | openssl x509 -noout -subject -issuer -enddate
```

This shows only the web certificate. To see them all, also the STS certificate, use Broadcom's **vCert** tool ([KB 385107](https://knowledge.broadcom.com/external/article/385107)): [step 1 of the runbook](../runbooks/certificate-rotation.md#step-1-check-the-dates).

| You see | Likely cause |
|---|---|
| Browser warning, date is good | The browser doesn't know the CA. Install the CA root on the computers |
| Browser warning, date is over | [Renew the vCenter certificate](../runbooks/certificate-rotation.md#step-2-renew) |
| *Signing certificate is not valid*, or *no healthy upstream* | [STS certificate](#nobody-can-log-in) |
| Only one product can't connect | [Trust after a renewal](#a-product-cant-connect-after-a-renewal) |
| Only one host | [ESXi host](#esxi-host-certificate) |

## Nobody can log in

The usual cause is an expired STS certificate ([KB 316619](https://knowledge.broadcom.com/external/article/316619)).

1. Take the powered-off snapshot or make sure that you have the backup.
2. Download **vCert** ([KB 385107](https://knowledge.broadcom.com/external/article/385107)), and copy it to vCenter.
3. Run it as `root`, and check the status of all certificates.
4. Replace **only** what has expired.
5. Restart the services when vCert asks, then test the login.

**Don't use** `certificate-manager` option 8 to repair one certificate. It replaces all of them. Broadcom recommends vCert, because of known problems with the built-in tool in vCenter 8.

## A product can't connect after a renewal

Each product stored the old certificate. Accept the new one there:

| Product | Where |
|---|---|
| NSX | **System → Fabric → Compute Managers**, select vCenter, **Edit**, **Save** without changes, then accept the new thumbprint ([KB 323341](https://knowledge.broadcom.com/external/article/323341)) |
| SRM and vSphere Replication | Page on port 5480 of each appliance, **Reconfigure**. Then reconnect the site pair ([KB 320615](https://knowledge.broadcom.com/external/article/320615)) |
| Aria Operations for Logs | **Integration → vSphere**, edit the vCenter, **Test connection**, accept, **Save** ([KB 381451](https://knowledge.broadcom.com/external/article/381451)) |
| Aria Operations | Validate the connection to vCenter again and accept the certificate ([KB 432916](https://knowledge.broadcom.com/external/article/432916)) |
| Backup software | Open the vCenter entry and accept the new certificate |

All of Broadcom's articles: [KB 367539](https://knowledge.broadcom.com/external/article/367539).

!!! danger "Don't delete vCenter from NSX"
    Removing and adding the compute manager again isn't needed. **Edit** and **Save** is enough.

## ESXi host certificate

Check it from any computer:

```bash
echo | openssl s_client -connect <host-fqdn>:443 2>/dev/null | openssl x509 -noout -issuer -enddate
```

Renew it in vCenter, one host at a time, connected and **not** in maintenance mode: **Configure → System → Certificate → Manage with VMCA → Renew**. If your own CA signed it, import a new one instead.

`certificate-manager` on vCenter does **not** renew host certificates.

## Verify

- [ ] vCert shows no expired certificate
- [ ] Local and domain users can log in
- [ ] All hosts are **Connected**
- [ ] Backup, NSX, SRM and Aria work
- [ ] The next date is in the calendar: [planning](../runbooks/certificate-renewal-planning.md)

## See also

- [Certificate Rotation Runbook](../runbooks/certificate-rotation.md)
- [Scenario: certificate expiry](../../topics/scenarios/certificate-expiry-rotation.md)
- [Virtualization Troubleshooting](index.md)
