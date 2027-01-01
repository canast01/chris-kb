---
description: "Aria Operations hardening: media checksums, root password and expiry, SSH, AllowGroups, FIPS and firewall hardening, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - security
  - vmware
---
# Aria Operations — Hardening

<div class="kb-summary">
Hardening VMware Aria Operations 8.18 following Broadcom's guide: check installation media, set a strong sha512 root password and expiry, keep SSH off except for troubleshooting, restrict SSH to a group, and turn on FIPS and firewall hardening where required.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Check media\nchecksum"
n_b: "Root password\nand expiry"
n_c: "SSH off"
n_d: "FIPS and\nfirewall hardening"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Checklist

1. Check the checksum of every OVA, bundle and patch you download.
2. The root password must use a sha512 hash (it starts with `$6$` in `/etc/shadow`); change it with `passwd` if not.
3. Root passwords expire after 365 days by default and can't be reinstated once expired. Set expiry with
   `passwd -x 365 root` and track it.
4. SSH is off by default. Turn it on only to troubleshoot (`systemctl enable sshd`, `systemctl start sshd`) and stop it
   afterwards (`systemctl stop sshd`). Turn off SSH as root as soon as you can.
5. SSH is limited to the `wheel` group by `AllowGroups` in `/etc/ssh/sshd_config`; change the group if you need
   separation of duties.
6. Turn on **FIPS** and **firewall hardening** if your policy requires them.

---

## See also

- [Aria Operations — Access Control](../access-control/)
- [Aria Operations — Authentication](../authentication/)
- [Aria Operations Health Checks](../../operations/health-checks/)
