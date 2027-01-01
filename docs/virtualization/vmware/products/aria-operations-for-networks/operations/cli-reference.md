---
description: "Aria Operations for Networks 6.14 CLI: consoleuser login and the documented commands, from Broadcom's CLI guide."
tags:
  - aria-networks
  - operations
  - cli
  - vmware

---
# Aria Operations for Networks — CLI Reference

<div class="kb-summary">
The Aria Operations for Networks 6.14 command-line interface from Broadcom's CLI guide: log in as consoleuser over SSH or the console; each command has -h; key commands include show-service-status, services, disk-usage, support-bundle, pair-collector, backup-restore and custom-cert.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system. Earlier versions of this page used `systemctl`, Linux services and scripts as the `ubuntu` user; they've
been replaced with the documented CLI.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "SSH or console"
n_u: "consoleuser"
n_c: "(cli) prompt;\nTab completes, -h helps"
n_s -> n_u
n_u -> n_c
```

## Commands

| Command | Use |
|---|---|
| `show-service-status` | Status of services on the VM |
| `services {start,stop,restart} {all,launcher-service,nginx,ntp}` | Control services |
| `show-version` / `show-version history` | Version, and upgrade and patch history |
| `show-connectivity-status` | Connectivity to the platform and support services |
| `show-config` | Current appliance configuration |
| `disk-usage` | Disk partition usage |
| `support-bundle {list,create,delete}` | Support bundles on this VM |
| `support-tunnel` | Enable or disable the support tunnel |
| `pair-collector platform-pair-status` / `set-platform` | Collector pairing |
| `backup-restore backup --action {add,update,get,delete,status}` | Backups |
| `custom-cert {copy,apply,list,remove,display}` | Custom UI certificate |
| `online-upgrade {show,enable,disable}` | Online upgrade |
| `modify-password`, `ntp`, `set-web-proxy`, `change-network-settings` | Appliance settings |
| `ping`, `nslookup`, `telnet` | Network tests |
| `ssh-service` | Enable or disable SSH |
| `appliance-reboot now` | Reboot |

---

## See also

- [AON Operational Procedures](../procedures/)
- [AON Scripts](../scripts/)
- [AON Health Checks](../health-checks/)
