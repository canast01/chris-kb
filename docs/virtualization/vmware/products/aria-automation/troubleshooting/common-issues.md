---
description: "Aria Automation common issues: failed deployments, startup order, NSX-V and F5 load balancer settings and Workspace ONE Access resets, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - troubleshooting
  - vmware
search:
  boost: 1.5
---
# Aria Automation — Common Issues

<div class="kb-summary">
Common VMware Aria Automation 8.18 problems from Broadcom's guide: failed deployments, services not starting after power-on, load balancer settings (NSX-V idle timeout, F5 OneConnect), and Workspace ONE Access associations broken by vracli reset vidm.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Symptom"
n_t: "Table below"
n_g: "Guide section"
n_s -> n_t
n_t -> n_g
```

| Symptom | Cause or fix from the guide |
|---|---|
| A deployment failed | In Assembler, **Deployments > Deployments**, open the card and its history to find the error; retry once a temporary problem has cleared |
| Services don't start after power-on | Start Workspace ONE Access and load balancers first, then run `/opt/scripts/deploy.sh` and check pods |
| Installation timeouts with NSX-V balancing Workspace ONE Access | Raise the idle timeout to 5 minutes with an application rule `timeout http-keep-alive 300s` |
| Provisioning fails intermittently behind F5 BIG-IP | Turn off OneConnect on the virtual server (SSL pass-through doesn't work with it) |
| Console slow or provisioning fails behind F5 | The F5 licence may limit bandwidth |
| Users lose access to their deployments | `vracli reset vidm` was run; Broadcom says to avoid it |
| Disk filling with logs | `vracli disk-mgr` shows which service logs use space |

## Verify resolution

- The request succeeds and pods stay Running or Completed

---

## See also

- [Aria Automation — Diagnostics](../diagnostics/)
- [Aria Automation — Escalation](../escalation/)
- [Aria Automation — Health Checks](../../operations/health-checks/)
