---
tags:
  - ceph
  - security
description: "Ceph security: keys and rights, encryption of disks and network traffic, and the first steps for a safer cluster."
---
# Ceph — Security

<div class="kb-summary">
Who may use the cluster, and how the data is protected.

*Applies to: Ceph Squid (19.2), Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

<div class="kb-grid kb-grid-2">

<a class="kb-card" href="access-control/">
  <strong>Access Control</strong>
  <span>Give each app only the rights and pools it needs.</span>
</a>

<a class="kb-card" href="authentication/">
  <strong>Authentication</strong>
  <span>Protect keys, and change them safely.</span>
</a>

<a class="kb-card" href="encryption/">
  <strong>Encryption</strong>
  <span>Disks, block images, S3 objects and network.</span>
</a>

<a class="kb-card" href="hardening/">
  <strong>Hardening</strong>
  <span>Update, limit the network, keep a log.</span>
</a>

</div>

## Start with these four

1. **Update.** Older versions let a normal user become admin or read secrets. See [Release Notes](../release-notes.md).
2. **Protect `client.admin`.** This key can do everything. Keep it only on the admin servers.
3. **One key for each app,** with rights for its own pool only.
4. **Keep the storage network closed.** Only servers that use Ceph should reach it.

!!! warning "Encrypted disks don't protect against a stolen key"
    Disk encryption helps when somebody takes a disk away. A user with a valid key still reads the data.
