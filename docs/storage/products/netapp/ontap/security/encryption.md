---
tags:
  - netapp
  - security
search:
  boost: 1.5
description: "Encrypt ONTAP data on disk and on the network: choose the key manager, encrypt volumes, save the keys, and change certificates safely."
---
# ONTAP — Encryption

<div class="kb-summary">
Choose where the keys live, encrypt the volumes, and save the keys. Then protect the data on the network.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "Key server needed,\nor already there?" {shape: diamond}
x: "External keys (KMIP)\nat least 2 servers"
o: "Onboard keys\nin the cluster"
s: "Save the passphrase\nAND the key backup\noutside the cluster"
v: "Encrypt the volumes"
q -> x: "yes"
q -> o: "no"
o -> s -> v
x -> v
```

## Before you begin

- **Access:** the `admin` role on the cluster
- **Way back:** keep one admin session open, and test every change from a **second** window. Make sure you can reach the Service Processor too
- **Test:** try it on a test system first, and get approval for the real one

!!! danger "Lost keys mean lost data"
    Nobody can read the data without the keys, not even NetApp. Save them **before** you encrypt the first volume.

## Which Kind?

| | NVE | NAE | NSE |
|---|---|---|---|
| Encrypts | One volume | All volumes of an aggregate | The whole drive |
| Keys | One per volume | Shared in the aggregate | In the drive |
| Saves space across volumes | No | **Yes** | Yes |
| Secure purge of single files | **Yes** | No | No |
| Needs | Any drive | Any drive | Special drives |

**In short:** take **NAE**, and use NVE when a volume needs its own key. With a key manager and the license (part of ONTAP One), **new** aggregates use NAE by themselves. Old volumes stay as they are.

Source: [NetApp Volume Encryption](https://docs.netapp.com/us-en/ontap/encryption-at-rest/configure-netapp-volume-encryption-concept.html).

## Keys in the Cluster

```bash
security key-manager onboard enable
```

It asks for a passphrase with 32 to 256 characters. Then save the backup:

```bash
set -privilege advanced
security key-manager onboard show-backup
set -privilege admin
```

**Keep both** in your password safe, and not on this cluster. After you add a node, run `security key-manager onboard sync`.

## Keys on a Key Server

Use at least two servers. Every node must reach them on port 5696.

```bash
# 1. The certificate and key of the cluster itself: type "client"
security certificate install -vserver <cluster-name> -type client
# 2. The CA of the key server
security certificate install -vserver <cluster-name> -type server-ca
security certificate show -vserver <cluster-name> -type client
# 3. Connect
security key-manager external enable -vserver <cluster-name> -key-servers <server1>:5696,<server2>:5696 -client-cert <client-cert-name> -server-ca-certs <ca-cert-name>
security key-manager external show-status
```

**Good:** `available` for every node and every server.

!!! warning "Don't store the key server on this cluster"
    After a power failure, the cluster needs the keys to start its volumes. The key server would need the volumes to start.

Source: [External keys](https://docs.netapp.com/us-en/ontap/encryption-at-rest/enable-external-key-management-96-later-nve-task.html).

## Encrypt a Volume

```bash
# Which ones are not encrypted yet?
volume show -is-encrypted false
# Encrypt in place. Users go on working, but it costs speed
volume encryption conversion start -vserver <svm> -volume <volume>
volume encryption conversion show
```

Too slow for the users? Use `volume encryption conversion pause`, and later `resume`. You can't cancel it.

**SnapLock volumes** can't be encrypted this way.

**To NAE:** move the volume to an aggregate with NAE:

```bash
storage aggregate show -fields encrypt-with-aggr-key
volume move start -vserver <svm> -volume <volume> -destination-aggregate <nae-aggregate> -encrypt-with-aggr-key true
```

**New key for an NVE volume:** `volume encryption rekey start -vserver <svm> -volume <volume>`.

**Drives with NSE:** `storage encryption disk show`. The mode `open` means that the drive is **not** protected.

## On the Network

| Traffic | Protection | Check |
|---|---|---|
| Admin pages, API | TLS 1.2 and 1.3 | `security config show` |
| Between clusters (SnapMirror) | TLS, for peers made since 9.6 | `cluster peer show -instance` |
| SMB | SMB 3 encryption, per SVM or share | `vserver cifs security show -fields is-smb-encryption-required` |
| NFS | Kerberos with `krb5p` | [Authentication](authentication.md#kerberos-for-nfs) |

Peers from before 9.6 stay unencrypted until you [turn it on](https://docs.netapp.com/us-en/ontap/peering/enable-cluster-peering-encryption-existing-task.html).

## Change the Web Certificate

**Install the new one first. Delete the old one last.** The other way round, System Manager and the API can fail.

```bash
# 1. Make the request. It also prints the private key: keep it safe
security certificate generate-csr -common-name <cluster-fqdn> -size 2048 -hash-function SHA256
# 2. Your CA has signed it? Install it. You paste certificate, key and CA chain
security certificate install -vserver <cluster-name> -type server
# 3. Note the serial number and the CA of the new one
security certificate show -vserver <cluster-name> -type server -fields common-name,serial,ca,expiration
# 4. Use it
security ssl modify -vserver <cluster-name> -ca <ca> -serial <serial>
security ssl show -vserver <cluster-name>
```

Now open System Manager in a new window, and look at the certificate. Only when it's right, delete the old one **by its serial number**.

**Get a warning before the next one ends:** watch for the events `mgmtgwd.certificate.expiring` and `mgmtgwd.certificate.expired`.

## FIPS Mode

Turn it on only if a rule demands it. It can lock you out:

- SSH keys of a type that FIPS doesn't allow **stop working**. Since 9.11.1, only `ecdsa-sha2-nistp256` is allowed. `ssh-rsa` and `ssh-ed25519` are not
- Certificates with RSA 4096 can't be installed
- MetroCluster and SVM disaster recovery need it on **both** sides

Change the keys first, and test them. All steps: [NetApp FIPS](https://docs.netapp.com/us-en/ontap/networking/configure_network_security_using_federal_information_processing_standards_fips.html).

## Verify

- [ ] `volume show -is-encrypted false` lists nothing that should be encrypted
- [ ] `security key-manager key query` shows `true` under *Restored* on every node
- [ ] The passphrase and key backup are in the safe, and a second person can get them
- [ ] The browser shows the new certificate

## See also

- [ONTAP — Hardening](hardening.md)
- [ONTAP — Authentication](authentication.md)
- [ONTAP — Access Control](access-control.md)
