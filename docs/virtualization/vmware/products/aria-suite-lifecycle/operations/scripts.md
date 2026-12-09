---
description: "Aria Suite Lifecycle scripts: REST API swagger reference, request tracking, credential handling and safe failure handling, from Broadcom's 8.18 documentation."
tags:
  - aria-lcm
  - operations
  - vmware

---
# Aria Suite Lifecycle — Scripts

<div class="kb-summary">
Guidance for scripting against VMware Aria Suite Lifecycle: use the REST API documented at /api/swagger-ui, follow each request to completion, keep credentials out of scripts, and treat failures as unknown.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page had scripts built on API paths and commands we couldn't find in Broadcom's
guide; they've been removed.

```mermaid
flowchart LR
    A["API call<br/>(from swagger-ui)"] --> B["Request ID"] --> C["GET /lcm/request/api/v2/<br/>requests/ID until done"]
    C -->|"failed or timeout"| D["UNKNOWN, alert"]
```

## Guidance

- Use only endpoints in your appliance's reference at `https://<host>/api/swagger-ui/`.
- Calls that change things return a request; poll `/lcm/request/api/v2/requests/<id>` until it finishes.
- Read credentials from a vault or prompt, never from the script or command line.
- Treat errors, timeouts and empty results as UNKNOWN, not healthy.
- Prefer read-only calls; run upgrades and deletions by hand.

---

## See also

- [Aria Suite Lifecycle — CLI Reference](../cli-reference/)
- [Aria Suite Lifecycle — Procedures](../procedures/)
