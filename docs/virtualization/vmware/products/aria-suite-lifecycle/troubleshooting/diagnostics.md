---
description: "Aria Suite Lifecycle diagnostics: requests, /var/log/vrlcm logs, notifications and product log downloads, from Broadcom's 8.18 documentation."
tags:
  - aria-lcm
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Suite Lifecycle — Diagnostics

<div class="kb-summary">
Diagnostic sources for VMware Aria Suite Lifecycle 8.18: request details, the engine and service-layer logs, notifications, and product logs downloaded through Lifecycle.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page used commands that aren't in Broadcom's guide; they've been removed.

```mermaid
flowchart LR
    A["Request details"] --> B["vrlcm-server.log"] --> C["vrlcm-xserver.log"] --> D["Product logs"]
```

## Steps

1. Open the failed request in **Requests** and note the failed step and message.
2. Over SSH as root, read `/var/log/vrlcm/vrlcm-server.log` (engine) around that time.
3. Read `/var/log/vrlcm/vrlcm-xserver.log` (service layer) for API and UI errors.
4. If the problem is in a product, use **Download private cloud product logs** on its environment.

## Verify resolution

- The cause is found and the request succeeds when retried

---

## See also

- [Aria Suite Lifecycle — Common Issues](../common-issues/)
- [Aria Suite Lifecycle — Escalation](../escalation/)
