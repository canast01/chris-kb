---
description: "Aria Operations for Logs scripts: REST API at /rest-api, sessions on port 9543, credential handling and safe failure handling."
tags:
  - aria-logs
  - operations
  - vmware
---
# Aria Operations for Logs — Scripts

<div class="kb-summary">
Guidance for scripting against VMware Aria Operations for Logs: use the REST API documented on the appliance at /rest-api, keep credentials out of scripts, and treat failures as unknown.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page had scripts built on API endpoints we couldn't check; they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "POST /api/v2/sessions\n(port 9543)"
n_b: "Bearer token"
n_c: "API call from\nthe /rest-api reference"
n_d: "UNKNOWN, alert"
n_a -> n_b
n_b -> n_c
n_c -> n_d: "error or timeout"
```

## Guidance

- Use only endpoints listed in your appliance's own reference at `https://<host>/rest-api`.
- Start a session with a POST to `/api/v2/sessions` on port 9543 and use the returned token. Broadcom's STIG
  documentation shows a session lasting 1,800 seconds.
- Read credentials from a vault or a prompt, never from the script or the command line.
- Treat an error, timeout or empty result as UNKNOWN, not healthy.
- Prefer read-only calls. Don't script node removal or restarts.

---

## See also

- [Aria Operations for Logs — CLI Reference](../cli-reference/)
- [Aria Ops for Logs — Procedures](../procedures/)
