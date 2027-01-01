---
description: "Aria Automation troubleshooting: failed deployments, pods, load balancers, log bundles and escalation, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Automation — Troubleshooting

<div class="kb-summary">
Troubleshooting VMware Aria Automation 8.18: failed deployments in Assembler, pods that aren't running, load balancer problems documented by Broadcom, log bundles and escalation.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. Decide first whether one deployment failed (start in Assembler) or the platform is unhealthy (start with
the pods).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Symptom"
n_q: "One deployment\nor platform?" {shape: diamond}
n_d: "Assembler: deployment\nhistory and errors"
n_p: "kubectl get pods,\nvracli status"
n_b: "vracli log-bundle,\nBroadcom case"
n_s -> n_q
n_q -> n_d: "deployment"
n_q -> n_p: "platform"
n_d -> n_b
n_p -> n_b
```

- [Common Issues](common-issues.md)
- [Diagnostics](diagnostics.md)
- [Known Issues](known-issues.md)
- [Escalation](escalation.md)

## Verify resolution

- The deployment succeeds when retried, and all pods are Running or Completed
