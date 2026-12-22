---
tags:
  - nutanix
  - security
  - encryption
description: "Nutanix data-at-rest encryption: what can't be undone, choosing a key manager, turning it on, backing up keys, and encryption between nodes."
---
# Nutanix — Encryption

<div class="kb-summary">
Encrypt the data on a cluster's disks and the traffic between its nodes. Software encryption can't be turned off again, so read the warnings first.

*Applies to: AOS 7.x*
</div>

---

## Before you begin

!!! danger "Read this before you turn on encryption"
    - **You can't turn off software encryption.** You also can't cancel it once it starts.
    - **If you lose the keys, you lose access to the data of the whole cluster**, even when only one container is encrypted.
    - If you start with container encryption, you can't change to whole-cluster encryption later.

- **License:** NCI Pro or Ultimate from AOS 7.3. Older versions need Ultimate, or Pro with an add-on.
- **Backups:** have a recent, tested backup on other storage.
- **Health:** all checks must pass, and data resiliency must be OK.
- **Key plan:** decide who keeps the key backup, and where. It must not be only on the cluster it protects.

---

## Choose the type and the key manager

```d2
direction: down

q0: "Self-encrypting drives\nin every node?" {shape: diamond}
q1: "Must keys be kept in\na separate key server?" {shape: diamond}
q2: "How many nodes?" {shape: diamond}
sed: "Drive encryption\nneeds an external key server"
ext: "Software encryption\nwith an external key server (KMIP)"
loc: "Software encryption\nwith the local key manager"
rem: "Software encryption\nwith the remote key manager\n(keys in Prism Central)"

q0 -> sed: "yes"
q0 -> q1: "no"
q1 -> ext: "yes"
q1 -> q2: "no"
q2 -> loc: "3 or more"
q2 -> rem: "1 or 2"
```

| Key manager | Use it for | Note |
|---|---|---|
| **Native, local** | Clusters of three or more nodes | Nothing extra to run |
| **Native, remote** | One- and two-node sites | The cluster must be registered to Prism Central |
| **External (KMIP)** | Rules that require separate keys, and self-encrypting drives | Port 5696. The key servers must be highly available, because nodes need them to unlock data |

Never run the only external key server as a VM on the cluster it protects. After a full power loss, neither could start.

| Scope | When |
|---|---|
| **Entire cluster** | The normal choice. New containers are covered automatically |
| **Storage containers** | Only some data needs it. You must turn it on for every new container yourself |

---

## Turn it on

1. In Prism Element, go to **Settings → Data at Rest Encryption → Create Configuration**.
2. Choose **Encrypt the entire cluster** or **Encrypt storage containers**, then **Save Encryption Type**.
3. Choose the key management service and save it. For an external server, add its certificates and addresses, then use **Test all nodes**. Every node must show **Verified**.
4. Choose **Enable Encryption**, type `ENCRYPT`, and confirm.
5. **Back up the keys now.** See the next section.

Existing data is encrypted in the background, which can take 24 to 36 hours or more. VMs keep running.

```bash
ncli data-at-rest-encryption get-status
```

---

## Back up the keys

With a native key manager, make a backup right after you turn on encryption, and again after every key change.

```bash
ncli data-at-rest-encryption backup-software-encryption-keys file-path=<path-and-filename>
```

Protect the file with a password (the command also has a `password=` option, but that puts the password in the shell history). Then:

1. Copy the file **off the cluster**, to a place that needs separate access.
2. Store the password somewhere else, such as your password vault.
3. Delete the copy on the CVM.
4. Write down the date and the cluster name.

With an external key server, back up that server the way its vendor describes.

---

## Change the keys

```bash
# Software encryption: change the master key
ncli data-at-rest-encryption rekey-software-encryption-keys

# Self-encrypting drives
ncli data-at-rest-encryption rekey-disks
```

Check first that the status is healthy and every node reaches the key manager. Make a new key backup afterwards. Keep the old backup until the new one is safely stored.

!!! warning "Before you remove a drive or node that uses self-encrypting drives"
    Test the key server connection first. It must show **Verified** for every node, or the drive or node will be locked.

---

## Encrypt traffic between the nodes

This protects data while it's copied between the CVMs of one cluster. You can turn it off again.

1. In Prism Central, open **Infrastructure → Hardware → Clusters**.
2. Select the cluster, then **Actions → Enable Data-in-Transit Encryption**.
3. Confirm with **Enable**.

It uses CPU on every node, so try it on a test cluster or watch latency after the change.

---

## If something goes wrong

| Symptom | What to do |
|---|---|
| A node fails the certificate test | Check port 5696, the node's certificate and the server's authority. Don't turn on encryption until all nodes pass |
| Data isn't available after a restart | Check that the external key server is running and reachable. **Don't create a new configuration.** Open a priority 1 case |
| Encryption seems stuck | It runs at low priority. Compare the progress over a day before you open a case |

---

## Sources

- [Configuring data-at-rest encryption](https://portal.nutanix.com/page/documents/details?targetId=Nutanix-Security-Guide-v7_6:wc-security-data-encryption-aos-wc-t.html)
- [Data-in-transit encryption](https://portal.nutanix.com/page/documents/details?targetId=Nutanix-Security-Guide-v7_0:mul-configure-data-in-transit-encryption-pc-t.html)

## See also

- [Nutanix — Hardening](../hardening/)
- [Nutanix — Access Control](../access-control/)
