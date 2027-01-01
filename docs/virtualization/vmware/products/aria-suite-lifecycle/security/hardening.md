---
description: "Aria Suite Lifecycle hardening: root password hash and expiry, SSH control, sshd settings and ports, from Broadcom's 8.18 documentation."
tags:
  - aria-lcm
  - security
  - vmware

---
# Aria Suite Lifecycle — Hardening

<div class="kb-summary">
Hardening VMware Aria Suite Lifecycle 8.18 following Broadcom's Security Hardening chapter: strong hashed passwords and expiry, SSH only when needed, a hardened sshd configuration, and only the required ports.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Passwords:\nsha512, expiry"
n_b: "SSH off\nwhen not needed"
n_c: "sshd settings"
n_d: "Only required\nports"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Checklist

1. Check the root password uses a sha512 hash (`more /etc/shadow`); if not, set a new one with `passwd`.
2. Set password expiry to match your policy. Hardened appliance accounts default to 60 days, root to 365.
3. Turn SSH on only when needed: `/usr/bin/systemctl stop sshd` and `disable sshd` when finished. Products Lifecycle
   installs have SSH on by default; use each product's hardening guide.
4. In `/etc/ssh/sshd_config`, check the guide's values, for example `GatewayPorts no` and `GSSAPIAuthentication no`,
   and the listed ciphers and MACs.
5. Open only the [required ports](../architecture/ports.md) and disable unneeded ones.
6. Follow the guide's Java security hardening section.

---

## See also

- [Aria Suite Lifecycle — Access Control](../access-control/)
- [Aria Suite Lifecycle — Authentication](../authentication/)
- [Aria Suite Lifecycle — Health Checks](../../operations/health-checks/)
