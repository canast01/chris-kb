---
tags:
  - dell
description: "The Dell AIOps (formerly CloudIQ) REST API: how to sign in, what it can read, and what you must do somewhere else."
---
# Dell AIOps — CLI and API Reference

<div class="kb-summary">
Dell AIOps has no command line. It has a REST API that **only reads**.

*Applies to: Dell AIOps (formerly CloudIQ), REST API guide 1.1.0*
</div>

```d2
direction: down
k: "API key: lasts one year"
t: "Access token: lasts one hour"
r: "Read systems, capacity, performance"
s: "Change something: do it on the system"
k -> t -> r
r -> s: "the API can't"
```

The values below are from Dell's **AIOps REST API guide, version 1.1.0**. Older versions of this page, and of the CloudIQ page, used addresses that aren't in the guide, so they were removed.

| Item | Value in the guide |
|---|---|
| Get a token | `POST https://aiops.apis.dell.com/auth/oauth/v2/token` |
| API address | `https://aiops.apis.dell.com/aiops/public/rest/v1/` |
| List systems | `GET /systems` |
| Create an API key | **Admin > Integrations**, API tab (DevOps role) |
| When a new key works | After 5 to 10 minutes |
| How long they last | Token one hour, key one year (Dell white paper H15691) |

Source: [Dell AIOps: make your first calls](https://developer.dell.com/apis/807bd70d-d125-4ee6-9a41-4f61af66cffa/versions/1.1.0/docs/First-API-call.md)

## Sign in and list systems

1. Create the key, then select **View Key** to get the client ID and secret. Put them in your vault
2. Send both in the body of the token request
3. Send the token as `Authorization: Bearer <token>`
4. `GET /systems` returns a `results` list, and `paging.total_instances` gives the total. Each system can include `health_score`, `health_state` and `last_contact_timestamp`

Use [aiops_health.py](../../apex-storage-as-a-service/operations/scripts.md) instead of typing secrets into commands. It reads them from environment variables.

For other data, take the address and field names from [Dell's API reference](https://developer.dell.com/apis/products/analytics/cloudiq). We haven't checked them, so they aren't listed here.

## Things the API can't do

| Task | Where to do it instead |
|---|---|
| Clear an alert | On the system itself |
| Make a report | **Reports** menu |
| Add or change tags | **Admin > Tags** |
| Choose emails | Each person, in **Admin > Settings > Notifications** |

## If it fails

| Answer | Likely cause | What to do |
|---|---|---|
| 401 | The token is over 1 hour old, or the key is over 1 year old | Get a new token, or make a new key |
| 404 | The address came from an old example | Use Dell's API reference |

## See also

- [Scripts](../scripts/index.md)
- [Integration](../architecture/integrations.md)
- [Dell AIOps — Overview](../index.md)
