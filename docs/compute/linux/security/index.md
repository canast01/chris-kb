---
tags:
  - security
  - linux
description: "Secure Linux servers: SSH keys, a central directory, sudo, SELinux and AppArmor, encryption and hardening."
---
# Linux — Security

<div class="kb-summary">
Control who can sign in, what they can do, and how data is protected.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="authentication/">
  <strong>Authentication</strong>
  <span>SSH keys, a central directory, password rules and lockouts.</span>
</a>

<a class="kb-card" href="access-control/">
  <strong>Access Control</strong>
  <span>File permissions, <code>sudo</code>, SELinux and AppArmor.</span>
</a>

<a class="kb-card" href="encryption/">
  <strong>Encryption</strong>
  <span>Encrypted disks, TLS certificates and encrypted files.</span>
</a>

<a class="kb-card" href="hardening/">
  <strong>Hardening</strong>
  <span>Remove what you don't use, turn on the firewall, and watch for changes.</span>
</a>

</div>

!!! warning "Don't turn SELinux or AppArmor off"
    When an app is blocked, find the reason in the log and allow only that. Turning the protection off for everything hides the problem and opens the server. See [Access Control](access-control/index.md).
