---
tags:
  - netapp
  - security
description: "How to secure Keystone Collector, limit the data it sends and control access."
---
# NetApp Keystone Security

<div class="kb-summary">
How to secure Keystone Collector, limit the data it sends and control access.

*Applies to: Keystone STaaS*
</div>

```d2
direction: down

limited_access: "Limited access" {shape: rectangle}
secure_collector: "Secure Collector" {shape: rectangle}
private_data_removed: "Private data removed" {shape: rectangle}
encrypted_upload: "Encrypted upload" {shape: rectangle}

limited_access -> secure_collector
secure_collector -> private_data_removed
private_data_removed -> encrypted_upload
```

## Before you begin

- **Agreement:** your Keystone agreement and who runs the service decide what applies to you
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check with your KSM (Keystone Success Manager) or partner
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real Keystone system**

---

## Who is responsible

This depends on your offering, who runs it and your contract, so there's no
responsibilities table here. Get these in writing:

- Who patches and upgrades each part, including the Collector
- Who can sign in, how access is approved and where it's logged
- How NetApp or your partner tells you about planned and emergency work

Source: [operational models](https://docs.netapp.com/us-en/keystone-staas/concepts/operational-models.html)

## Keystone Collector Security

- [ ] **Remove Private Data** is on. This doesn't affect billing
- [ ] Certificate checks, automatic updates and package checks are on
- [ ] The first admin password was changed. vCenter stores the one entered during setup
      **in a form that can be recovered**
- [ ] Only approved admin computers can connect with SSH
- [ ] Only approved monitoring systems are on the health check allow list
- [ ] Service accounts have only the access they need, and passwords are kept in a vault
- [ ] Only the [required ports](../architecture/ports/) are open. The Collector **does**
      need some incoming connections, such as SSH

On the vSphere Collector, use its own tools to change the operating system. Other changes
may make it less secure. Sources: [Collector security](https://docs.netapp.com/us-en/keystone-staas/installation/security.html),
[vSphere setup](https://docs.netapp.com/us-en/keystone-staas/installation/vapp-installation.html)

### What the Collector sends

The old claim that it sends only capacity data was wrong. It also sends storage system
details and information about **its own server**, including its hostname, IP address,
installed packages and Keystone service logs. Performance data is optional. **Remove
Private Data** removes storage details such as cluster, SVM, volume, LUN and bucket names.
Don't assume it removes the Collector's own details. See
[everything NetApp lists](https://docs.netapp.com/us-en/keystone-staas/installation/data-collection.html).

## Storage Security

ONTAP and StorageGRID security still matter. Agree on who manages encryption and keys,
admin roles, export and share access, SAN access and audit logs. See
[ONTAP Security](../../ontap/security/).

## Access Control

NetApp uses its **ITOM monitoring** service to monitor systems and connect for
troubleshooting. You choose whether to turn on **remote sessions**. Ask NetApp or your
partner what they can access, how you'll be told and how to get access logs. The old page
made promises about these that the guides used here don't support. Source:
[data flow](https://docs.netapp.com/us-en/keystone-staas/concepts/data-flow.html)

## Compliance

Ask NetApp for **current reports that cover your service**. This page used to list
certifications and promise where data would stay, without a source. NetApp says its ITOM
monitoring service complies with GDPR and CCPA, but **that doesn't cover your whole
Keystone service**. Remember to include usage data sent to NetApp in your review.

---

## See also

- [Keystone — Ports](../architecture/ports/)
- [Keystone — Vendor Support](../vendor-support/)
