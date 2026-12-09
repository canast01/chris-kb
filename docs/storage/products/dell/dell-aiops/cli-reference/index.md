---
tags:
  - dell
---
# Dell AIOps — CLI and API Reference

```d2
direction: right

sign_in_and_list_systems: "Sign in and list systems" {shape: rectangle}
things_the_api_can_t_do: "Things the API can't do" {shape: rectangle}

sign_in_and_list_systems -> things_the_api_can_t_do
```

Dell AIOps has no CLI of its own. It has a **read-only REST API**. The values below are from Dell's **AIOps REST API
guide, version 1.1.0**; the API calls this page had before used other hosts and endpoints that aren't in the guide,
so they were removed.

| Item | Value in the guide |
|---|---|
| Get a token | `POST https://aiops.apis.dell.com/auth/oauth/v2/token` |
| API address | `https://aiops.apis.dell.com/aiops/public/rest/v1/` |
| List systems | `GET /systems` |
| Create an API key | Dell AIOps portal: **Admin / Integrations / API** (DevOps role) |
| When a new key works | After 5 to 10 minutes |
| Token / credential life | Token one hour, client credentials one year (Dell white paper H15691) |

Source: [Dell AIOps: make your first calls](https://developer.dell.com/apis/807bd70d-d125-4ee6-9a41-4f61af66cffa/versions/1.1.0/docs/First-API-call.md)

## Sign in and list systems

Send the client ID and secret in the body of the token request, then send the token as
`Authorization: Bearer <token>`. `GET /systems` returns a `results` list, and `paging.total_instances` gives the
total. Each system can include `health_score`, `health_state` and `last_contact_timestamp`.

Use the tested script [aiops_health.py](../../apex-storage-as-a-service/operations/scripts/) instead of typing
secrets into commands. It reads the client ID and secret from environment variables loaded from your vault.

For other data (alerts, health issues, capacity, performance), take the endpoint and field names from Dell's API
reference; they aren't listed here because they haven't been checked against it. The API can't acknowledge,
dismiss or change anything.

## Things the API can't do

| Task | Where to do it instead |
|---|---|
| Acknowledge or clear an alert | On the system itself |
| Create or download a report | **Reports** menu (export PDF/CSV, or schedule by email) |
| Tags | **Admin > Tags** |
| Notifications | Each user in **Admin > Settings > Notifications**; webhooks on the Integrations page |

---

## See also

- [Dell AIOps — Overview](../../)
