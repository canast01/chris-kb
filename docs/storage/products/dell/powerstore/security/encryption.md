---
tags:
  - dell
  - security
description: "How to protect PowerStore encryption keys, certificates and network traffic, and erase data safely."
---
# PowerStore — Encryption

<div class="kb-summary">
How to protect PowerStore encryption keys, certificates and network traffic, and erase data safely.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "Check encryption and key ownership" {shape: rectangle}
s2: "Protect and test key access" {shape: rectangle}
s3: "Plan for a key service outage" {shape: rectangle}
s4: "Get approval for key changes" {shape: rectangle}
s5: "Back up the new keystore and check it" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

CLI names, roles and version details come from Dell's **PowerStore CLI Reference Guide 5.x
(Rev. A14)** on the [Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). The rest is general safety advice. Use the Security
Configuration Guide for your version. Nothing here was run on a real array.

## Check Data at Rest Encryption

Keystore backup only works on systems that support **Data at Rest Encryption and have it
turned on**. **Don't assume that every model or order includes it.** Check the status and
compliance documents for your exact model and version. Encryption helps protect lost or
stolen disks. It **doesn't stop** someone with access from reading or deleting data.

## Back Up the Keystore

!!! danger "Rotating the keys makes old keystore backups useless"
    Rotation is available in 5.0 and later. It makes new keys and a new backup archive.
    Dell says the **old keys and archives are no longer useful**. **Download the new archive
    after every rotation.**

1. Download the keystore archive using the guide for your version. Get a new one whenever
   Dell says the keys have changed.
2. Record its array, time and checksum. Keep protected copies **off the array**, in more
   than one secure place.
3. Limit who can open it. Make sure the right people can get it **when the array or site is
   down**.
4. Check with Dell Support how and when it would be used. **A download doesn't prove that
   data can be recovered.** It also doesn't replace a data backup.
5. Mark old copies as out of date. Don't delete them until the new copies are checked and
   your company's rules allow it.

## Use an Outside Key Server

PowerStoreOS 3.0 and later can use **KMIP** key servers.

!!! danger "Losing the key service could stop you reaching your data"
    Don't turn KMIP on or off, or remove a key server, just to test it. Check with Dell
    Support how to recover, **and whether you can undo the change**.

1. Check that your key server and version are supported. **Don't use a product list from an
   old page.**
2. Plan for key server, network, certificate and site failures. Find out what happens if
   PowerStore **restarts while no key server is available**.
3. Back up the keys using the key server's guide, and test restoring them away from
   production. Protect them from being deleted.
4. Keep storage and key server access separate. Monitor certificates and every key server.
5. Get approval, and follow the guides for both products. Check every appliance before you
   change or remove anything else.

## Rotate Keys

Check **why** you need to rotate them, the health of every appliance, and that you can
recover. Get Dell's advice for your version. Afterwards, check that it worked on **every
appliance**. Then download, protect and check the **new keystore archive**.

## Replace a Certificate

1. Find out **what uses it**, such as administrators, replication, import, VMware, backup
   and monitoring. Record when it expires.
2. Follow the guide for your version and certificate type. If it supports it, use
   PowerStore's certificate request (CSR) process so the private key doesn't have to leave
   the array. Never put a private key in a command, ticket or chat.
3. Check the names, full trust chain, dates and permitted uses. **Don't accept a thumbprint
   until its owner confirms it another way.**
4. Have a way to get back in. Replace it in approved downtime, then check **every
   connection**.

## Protect Network Traffic

Check each connection on its own, including administration, replication, Metro, iSCSI,
NVMe/TCP, NFS and SMB. **One being encrypted doesn't mean the others are.** A separate VLAN
**doesn't encrypt traffic**, and Fibre Channel isn't encrypted just because it's a separate
network. Use the guide for your version, and ask your security team what each needs.

Before you change TLS, check **every client and tool**. A failed test could be a network
problem, so it doesn't prove an old protocol is turned off.

## Erase a Drive or Appliance

!!! danger "Erasing can destroy all its data permanently"
    There are **no erase steps to copy here**. Choosing the wrong drive or appliance can
    destroy data that you still need.

1. Check that its data isn't needed, including for replication, backups, legal holds or
   investigations. Test the recovery copy.
2. Match the model, service tag, slot and **serial number** with the approved record. Have
   the data owner and a second person check them.
3. Make sure it's no longer in use, then follow Dell's steps for that exact model.
4. Get proof that it worked. If it didn't, keep the item secure and follow your destruction
   process.

## Verify

- The **current** keystore archive is protected off the array, and its checksum matches
- You've planned and checked what to do if the keys, key service or site aren't available
- Certificates are trusted, **every connection works**, and expiry alerts have an owner
- Encryption has been checked for **each type of traffic** that needs it

---

## See also

- [Powerstore — Hardening](../hardening/)
- [Powerstore — Authentication](../authentication/)
- [Powerstore — Access Control](../access-control/)
