---
tags:
  - dell
---
# Dell AIOps — Scripts Reference

```d2
direction: right

aiops_health_check: "AIOps health check" {shape: rectangle}
before_you_write_your_own: "Before you write your own" {shape: rectangle}

aiops_health_check -> before_you_write_your_own
```

The Python script that was here used API hosts and endpoints that aren't in Dell's AIOps REST API guide (version
1.1.0), so it was removed.

## AIOps health check

Use **aiops_health.py**, on the [Dell APEX scripts page](../../apex-storage-as-a-service/operations/scripts/). It is
built from Dell's AIOps REST API guide 1.1.0 and is read-only:

- Signs in at `https://aiops.apis.dell.com/auth/oauth/v2/token` with a client ID and secret from environment
  variables (load them from your vault; never type the secret in a command)
- Calls `GET /systems` and checks each system's `health_state` and `last_contact_timestamp`
- Exit codes: **0** all systems Good and recent, **2** a system isn't Good, **3** UNKNOWN (error or missing,
  incomplete or out-of-date data: check by hand, don't treat it as healthy)

It was tested against test data only, not a live Dell AIOps tenant. Run it against your tenant and check the result
by hand before you rely on it.

## Before you write your own

- The API is read-only: scripts can report, not change anything
- Take endpoint and field names from Dell's API reference, not from examples on other sites
- A new API key works after 5 to 10 minutes; client credentials expire after one year
- Keep certificate checks on

---

## See also

- [Dell AIOps — Overview](../../)
