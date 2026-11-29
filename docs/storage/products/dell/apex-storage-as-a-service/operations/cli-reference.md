---
tags:
  - dell
  - operations
description: "How to use the Dell AIOps REST API to read system health, and what that API guide does not cover for APEX."
---
# APEX Storage as a Service — API Reference

<div class="kb-summary">
How to use the Dell AIOps REST API to read system health, and what that API guide does not cover for APEX.

*Applies to: APEX Storage-as-a-Service*
</div>
![APEX Storage as a Service — API Reference](../../../../../assets/storage-dell-apex-storage-as-a-service-operations-cli-refere.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Agreement:** check your Dell agreement for who does each task, and for response times
- **Changes:** get approval before you change firewalls, hosts or storage

---

## What the API covers

The calls on this page are from Dell's **AIOps REST API guide, version 1.1.0**. Dell
AIOps was called CloudIQ. The guide doesn't mention APEX subscriptions, billing, or
committed or burst capacity, so don't use these calls for billing. Ask Dell which
reports and APIs your agreement includes.

| Item | Value in the guide |
|---|---|
| Get a token | `POST https://aiops.apis.dell.com/auth/oauth/v2/token` |
| API address | `https://aiops.apis.dell.com/aiops/public/rest/v1/` |
| List systems | `GET /systems` |
| Create an API key | Dell AIOps portal: **Admin / Integrations / API** |
| When a new key works | After 5 to 10 minutes |

Source: [Dell AIOps: make your first calls](https://developer.dell.com/apis/807bd70d-d125-4ee6-9a41-4f61af66cffa/versions/1.1.0/docs/First-API-call.md)

## Sign in and list systems

Send the client ID and secret in the body of the token request. Then send the token as
`Authorization: Bearer <token>`. Tokens expire, so be ready to request a new one.

`GET /systems` returns a `results` list, and `paging.total_instances` gives the total.
Each system can include `health_score`, `health_state` and `last_contact_timestamp`.
The guide doesn't define score ranges, so this site doesn't set pass or fail scores.

Use [aiops_health.py](../scripts/) instead of typing secrets into commands:

```bash
# Load AIOPS_CLIENT_ID and AIOPS_CLIENT_SECRET from your password vault first.
# Don't type the secret in a command: it can be saved in your shell history.
python3 aiops_health.py
echo "Exit code: $?"
```

```text title="Example output (test data)"
OK: all 2 systems are Good and reported recently
Exit code: 0
```

| Exit code | Meaning | What to do |
|---|---|---|
| 0 | Every system was returned, reported recently and is "Good" | No action |
| 2 | At least one system isn't "Good" | Check it in Dell AIOps and contact Dell if needed |
| 3 | UNKNOWN: an error, or data that's missing, incomplete, repeated or out of date | Check by hand. **Don't treat it as healthy** |

Keep certificate checks on. If they fail, fix the trust or proxy problem.

---

## See also

- [Apex Storage As A Service — Procedures](../procedures/)
- [Apex Storage As A Service — Scripts](../scripts/)
- [Apex Storage As A Service — Health Checks](../health-checks/)
