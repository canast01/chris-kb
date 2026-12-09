---
description: "Aria Operations diagnostics: support bundles, cprc-cli -v -d all, connection tests and Troubleshooting Workbench, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Operations — Diagnostics

<div class="kb-summary">
Diagnostic tools for VMware Aria Operations 8.18: the admin interface's support bundles and logs, cprc-cli checks on cloud proxies, the connection tests in Broadcom's guide, and the Troubleshooting Workbench for monitored objects.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page used commands that aren't in Broadcom's guide; they've been removed.

```mermaid
flowchart LR
    A["Admin UI: Support<br/>Bundles, Logs"] --> B["cprc-cli -v -d all"] --> C["Connection tests"] --> D["Troubleshooting<br/>Workbench"]
```

## Steps

1. In `https://<primary-node>/admin`, **Support > Support Bundles** creates a bundle of logs and configuration;
   **Support > Logs** shows log files. Proxy bundles are under **Support Bundles (Cloud Proxy)**.
2. On a cloud proxy, `cprc-cli -v -d all` checks installation, network, services and connection, logging to
   `/var/log/support/cprc.analysis.log`.
3. For connection problems, the guide uses `ping`, `ip route`, `openssl s_client -showcerts -connect <address>:443` and
   `curl -v telnet://<address>:443`.
4. For monitored objects, the **Troubleshooting Workbench** finds metrics, events and property changes around a
   problem.

## Verify resolution

- The check that failed now passes, and the cause is recorded

---

## See also

- [Aria Operations — Common Issues](../common-issues/)
- [Aria Operations — Escalation](../escalation/)
