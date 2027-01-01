---
description: "Aria Operations for Logs common issues: disk space, AD sign-in, admin and root passwords, alerts to Aria Operations, .pak upgrade failures and agents, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - troubleshooting
  - vmware
search:
  boost: 1.5
---
# Aria Operations for Logs — Common Issues

<div class="kb-summary">
Common VMware Aria Operations for Logs 8.18 problems from Broadcom's troubleshooting section: running out of disk, failed AD sign-in, lost passwords, undelivered alerts, failed upgrades and agents that don't send logs.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Symptom"
n_t: "Table below"
n_g: "Broadcom guide\nsection"
n_s -> n_t
n_t -> n_g
```

| Symptom | What Broadcom's guide says |
|---|---|
| Node runs out of disk | Happens with small disks and no archiving, or when logs arrive faster than 3% of storage a minute. Add disk or archive to NFS |
| AD users can't sign in | Expired or locked accounts, wrong domain, connectivity, or clocks out of step with AD |
| All admin passwords lost | As root over SSH, run `li-reset-admin-passwd.sh` |
| Root password lost or locked | Follow Broadcom KB 53649 |
| Red icon: alerts not delivered to Aria Operations | Connectivity problem; it retries every minute. Open the icon for the error |
| "Signature of the PAK file cannot be validated" | Not a .pak file, incomplete upload, expired license, or too little root disk space |
| SMTP fails with STARTTLS on | See the guide's "SMTP does not work with STARTTLS option activated" |
| Agents don't send logs | Check the firewall, the agent's target server and port, and certificate trust |

## Verify resolution

- The symptom has gone and events from the affected sources arrive

---

## See also

- [Aria Operations for Logs — Diagnostics](../diagnostics/)
- [Aria Ops for Logs — Escalation](../escalation/)
- [Aria Operations for Logs — Health Checks](../../operations/health-checks/)
