---
tags:
  - netapp
  - security
description: "How to check cluster peer encryption and turn it on for older SnapMirror connections."
---
# SnapMirror — Encryption

<div class="kb-summary">
How to check cluster peer encryption and turn it on for older SnapMirror connections.

*Applies to: SnapMirror*
</div>
![SnapMirror — Encryption](../../../../../assets/storage-netapp-snapmirror-security-encryption.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

---

## Encryption in Transit

ONTAP encrypts the **cluster peer connection**. There's no encryption setting for each
relationship, and the old `-encryption-algorithm` option **doesn't exist**. If you relied
on it, check every peer connection now.

| ONTAP version | Default for a new peer connection |
|---|---|
| 9.6 and later | TLS 1.2 with AES-256 GCM |
| 9.15.1 and later | TLS 1.3 is also supported by default |

!!! warning "Check connections created on ONTAP 9.5 or earlier"
    **Upgrading doesn't encrypt them automatically.** Turn encryption on after both
    clusters run ONTAP 9.6 or later.

```bash
# On both clusters
cluster peer show -instance
cluster peer health show
cluster peer show -fields auth-status-operational,encryption-protocol
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/cluster-peer-show.html
```

`encryption-protocol` should be `tls-psk` on both clusters. Before you change it, ask
NetApp whether replication will be interrupted, and plan a maintenance window. Enter the
same new passphrase on both clusters when asked:

```bash
# Destination cluster
cluster peer modify <source-cluster> -auth-status-admin use-authentication -encryption-protocol-proposed tls-psk

# Source cluster
cluster peer modify <destination-cluster> -auth-status-admin use-authentication -encryption-protocol-proposed tls-psk
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/peering/enable-cluster-peering-encryption-existing-task.html
```

Check the peer connection again, then check that a transfer succeeds. Sources:
[turn on encryption](https://docs.netapp.com/us-en/ontap/peering/enable-cluster-peering-encryption-existing-task.html),
[peering requirements](https://docs.netapp.com/us-en/ontap/peering/prerequisites-cluster-peering-reference.html)

## Encryption at Rest

Peer encryption protects data only while it's being copied. Check encryption on **both the
source and destination volumes**. See
[ONTAP Encryption](../../../ontap/security/encryption/) for volume encryption and keys.
Make sure the DR site can still get its keys if the main site is down.

---

## See also

- [Snapmirror — Hardening](../hardening/)
- [Snapmirror — Authentication](../authentication/)
- [Snapmirror — Access Control](../access-control/)
