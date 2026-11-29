---
tags:
  - netapp
  - security
description: "How to set up sign-in for cluster peers, SnapMirror automation and the ONTAP Mediator."
---
# SnapMirror — Authentication

<div class="kb-summary">
How to set up sign-in for cluster peers, SnapMirror automation and the ONTAP Mediator.

*Applies to: SnapMirror*
</div>
![SnapMirror — Authentication](../../../../../assets/storage-netapp-snapmirror-security-authentication.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

---

## Intercluster Authentication

Use the [peering steps](../deploy/index.md#configure-cluster-peering). Let ONTAP generate the
passphrase, and enter it only when asked. Don't put it in a command, script or ticket.
Allow only the SVMs that need peering.

```bash
# On both clusters
cluster peer show -instance
cluster peer health show
cluster peer show -fields auth-status-operational,encryption-protocol
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/cluster-peer-show.html
```

Before you delete a peer, make sure nothing uses it.

## Automation accounts

Use a separate account with only the access it needs. A monitoring account should be
**read-only**, and shouldn't be able to run break, resync, restore or delete. See
[ONTAP Access Control](../../../ontap/security/access-control/).

## REST API Authentication

The [health check](../../operations/scripts/) uses a username and password over HTTPS. Keep
certificate checks on, and load the password from your vault. The old `security token`
commands aren't in NetApp's command reference, so don't use them. For other ways to sign
in, check NetApp's docs for your version.

## Active sync Mediator

Run this on **one** cluster. ONTAP also adds the Mediator to the other one. Enter the
password when asked:

```bash
snapmirror mediator add -peer-cluster <peer-cluster> -mediator-address <mediator-address> -username <mediator-user>

# Check both clusters
snapmirror mediator show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/snapmirror-mediator-add.html
```

The default port is **TCP 31784**. Don't remove the Mediator unless NetApp's steps for
your version tell you to.

---

## See also

- [Snapmirror — Access Control](../access-control/)
- [Snapmirror — Hardening](../hardening/)
- [Snapmirror — Encryption](../encryption/)
