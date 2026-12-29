---
tags:
  - dell
  - security
description: "What RecoverPoint encrypts, what it does not, and how to protect replication traffic, journals and certificates."
---
# RecoverPoint — Encryption

<div class="kb-summary">
What RecoverPoint encrypts, what it doesn't, and how to protect the rest.

*Applies to: RecoverPoint 4.1 guide. Check your own version*
</div>

!!! danger "Don't assume that replication traffic is encrypted"
    The RecoverPoint 4.1 security guide says traffic between RPAs **isn't encrypted by RecoverPoint itself**. It suggests a **VPN** on the link between the sites. Older versions of this site said the opposite. Check the guide for your version.

```d2
direction: down
adm: "Admin computer"
a: "RPAs: site A"
v: "VPN or encrypted link"
b: "RPAs: site B"
j: "Journal and copy" {shape: cylinder}
adm -> a: "HTTPS and SSH: encrypted"
a -> v: "Not encrypted by itself"
v -> b
b -> j: "Encrypt in the array"
```

## Before you begin

- **Access:** use your own account, with only the rights you need
- **Guide:** have Dell's guide for your **exact** product and version
- **Approval:** get change approval before you change anything
- **Records:** have an approved list of clusters, groups, copies, journals and owners

## What is encrypted

| Data | Encrypted? | What to do |
|---|---|---|
| Web interface | Yes, HTTPS | Install your own certificate |
| Command line | Yes, SSH | Check the host key the first time |
| **Traffic between sites** | **Not by RecoverPoint** (4.1) | Use a VPN or an encrypted link |
| Traffic to the array | Not covered in the guide | Keep the storage network separate |
| **Journals, copies and the repository** | **Not by RecoverPoint** | Encrypt them in the array |
| SNMP | Only if you set it up | Use SNMPv3 |
| LDAP | Only on port 636 | Don't use 389 |

## Traffic between sites

1. Ask the network team what protects the link **now**. A private line **isn't** the same as encryption
2. Use a site-to-site VPN, or encrypting network equipment
3. Test the speed and delay with encryption on, **before** production uses it. A slower link means the copy falls further behind
4. Raise an alert if the VPN goes down. Make sure traffic **stops**, and doesn't carry on unencrypted

## Journals and copies

A journal holds **real production data**, including data that people have since deleted.

- Encrypt journal, copy and repository disks in the array. Protect the copy **at least as well** as production
- Back up the encryption keys. **Without them, the copy can't be read**
- Make sure the recovery site can get its keys **when the main site is down**
- When you retire a journal, erase it as you would a production disk

RPAs don't keep replicated data on their own disks, but they do keep settings, logs and password hashes. **Erase an RPA's disk before it leaves the building.**

## Certificates

In the 4.1 guide, you change the web certificate in the Installation Manager: **Setup > Security Options > Change web server certificate**. You give it a private key and the certificate chain. RSA keys must be 2048 bits or longer.

1. Get a certificate from your company's certificate authority
2. **Protect the private key.** Don't email it, and delete temporary copies
3. Install it on **every RPA in every cluster**
4. Check the web interface, SRM, and anything else that connects
5. Set a reminder well before it expires

**If a browser shows a certificate warning, stop and find out why.** Don't click past it.

## Verify

- The network team can **show** that traffic between the sites is encrypted
- Journal, copy and repository disks show as encrypted in the array
- Every RPA shows the new certificate and its end date

## See also

- [Hardening](hardening.md)
- [Authentication](authentication.md)
- [Ports](../architecture/ports.md)
