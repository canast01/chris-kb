---
description: "Aria Suite Lifecycle troubleshooting: failed requests, log files and Broadcom's documented issues, from the 8.18 documentation."
tags:
  - aria-lcm
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Suite Lifecycle — Troubleshooting

<div class="kb-summary">
Troubleshooting VMware Aria Suite Lifecycle 8.18: reading the failed request, the engine and service-layer logs, and the problems Broadcom's guide documents.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. Open the failed request in **Requests** first: it shows the step and error.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Failed request"
n_r: "Request details"
n_l: "vrlcm-server.log\nvrlcm-xserver.log"
n_c: "Common Issues"
n_e: "Broadcom Support"
n_s -> n_r
n_r -> n_l
n_l -> n_c
n_c -> n_e
```

- [Common Issues](common-issues.md)
- [Diagnostics](diagnostics.md)
- [Known Issues](known-issues.md)
- [Escalation](escalation.md)

## Verify resolution

- The request succeeds when retried, and the product is healthy
