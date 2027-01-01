---
description: "Aria Suite Lifecycle health checks: requests, notifications, management stack health, Locker and log files, from Broadcom's 8.18 documentation."
tags:
  - aria-lcm
  - operations
  - vmware

---
# Aria Suite Lifecycle — Health Checks

<div class="kb-summary">
Health checks for VMware Aria Suite Lifecycle 8.18: requests, notifications, health monitoring of the Aria management stack, Locker expiry dates, and the appliance's own log files.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. The shell check needs SSH as root.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Requests"
n_b: "Notifications"
n_c: "Stack health"
n_d: "Locker expiry"
n_e: "Engine log"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Run This Routine

1. **Requests**: no failed or stuck requests.
2. **Notifications**: read and act on new ones.
3. If configured, health monitoring for the Aria management stack (**Configure health monitoring** in the guide) is
   green.
4. **Locker**: no certificate close to expiry.
5. On the appliance, look at the end of the engine log for recent errors:

```bash
tail -n 50 /var/log/vrlcm/vrlcm-server.log
```

```text title="What to look for"
ERROR lines around the time of a failed request. The service-layer log is /var/log/vrlcm/vrlcm-xserver.log.
```

## Verify

- No failed requests, no urgent notifications, and certificates valid

---

## See also

- [Aria Suite Lifecycle — Common Issues](../../troubleshooting/common-issues/)
- [Aria Suite Lifecycle — Procedures](../procedures/)
- [Aria Suite Lifecycle — CLI Reference](../cli-reference/)
