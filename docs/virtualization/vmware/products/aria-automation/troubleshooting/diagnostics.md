---
description: "Aria Automation diagnostics: deployment history, kubectl pods, vracli status, disk-mgr and log-bundle, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Automation — Diagnostics

<div class="kb-summary">
Diagnostic tools for VMware Aria Automation 8.18 from Broadcom's guide: deployment history in Assembler, pod status with kubectl, vracli status and disk-mgr, and the vracli log-bundle that collects logs from all nodes.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page used vracli subcommands that don't exist; they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Deployment\nhistory"
n_b: "kubectl get pods"
n_c: "vracli status,\ndisk-mgr"
n_d: "vracli log-bundle"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Steps

1. For a failed deployment, open it in Assembler and read the history and error messages.
2. On an appliance, `kubectl get pods --all-namespaces` (or `kubectl -n prelude get pods -o wide`) shows pods that
   aren't Running or Completed.
3. `vracli status` shows the appliance state; `vracli disk-mgr` shows disk use.
4. `vracli log-bundle` on one node collects logs from all reachable nodes into a `log-bundle-<date>T<time>.tar` file,
   and reports problems it found with workarounds. Use `--collector-timeout` for large or slow environments.

## Verify resolution

- The cause is found and the check that failed now passes

---

## See also

- [Aria Automation — Common Issues](../common-issues/)
- [Aria Automation — Escalation](../escalation/)
