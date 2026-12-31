---
tags:
  - netapp
  - security
description: "SnapMirror security: sign-in between clusters, who may change copies, encryption between sites, and a checklist."
---
# NetApp SnapMirror — Security

<div class="kb-summary">
Protect the connection between the clusters, and the rights to change copies.

*Applies to: SnapMirror in ONTAP 9*
</div>

<div class="kb-grid kb-grid-2">

<a class="kb-card" href="authentication/">
  <strong>Authentication</strong>
  <span>Sign-in for cluster peers, scripts and the Mediator.</span>
</a>

<a class="kb-card" href="access-control/">
  <strong>Access Control</strong>
  <span>Who may change or delete a copy.</span>
</a>

<a class="kb-card" href="encryption/">
  <strong>Encryption</strong>
  <span>Check it, and turn it on for older connections.</span>
</a>

<a class="kb-card" href="hardening/">
  <strong>Hardening</strong>
  <span>Checklist for network, accounts and alerts.</span>
</a>

</div>

## Start with these three

1. **Is the traffic between the clusters encrypted?** Older connections may not be. See [Encryption](encryption.md).
2. **Who can break or delete a copy?** Only a few people should. See [Access Control](access-control.md).
3. **Can an attacker delete both sides?** Use different admin accounts for each cluster, and keep some snapshots locked.

A mirror is **not a backup.** Deleted or encrypted files are copied too.
