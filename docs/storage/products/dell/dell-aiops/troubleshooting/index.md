---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Common Dell AIOps (formerly CloudIQ) problems: missing systems, old data, a gray score, emails that don't arrive, webhooks and API errors."
---
# Dell AIOps — Troubleshooting

<div class="kb-summary">
Common Dell AIOps problems, what usually causes them, and what to check first.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

!!! danger "Don't use the gateway commands from old CloudIQ pages"
    We couldn't find those commands, log folders or API addresses in Dell's guides, so they were removed. **Use the gateway's web page instead**, and ask Dell Support before you change anything from a command line.

```d2
direction: right
q: "What's wrong?"
old: "Old or missing data: check the system first"
ale: "No emails: check that person's settings"
web: "Webhook fails: check its delivery list"
api: "API fails: check the key's age"
q -> old
q -> ale
q -> web
q -> api
```

## Before you begin

- **Access:** an account with the Admin or Standard role. Webhooks and API keys also need the DevOps role
- **Gather first:** the system, the time, the exact message, and what changed recently
- **Remember:** no data **isn't** good news. Check the storage system directly

## Systems and data

| Problem | Likely cause | What to do |
|---|---|---|
| A system is missing | It isn't connected, cloud monitoring is off, its contract ended, or a filter hides it | Follow [Diagnostics](diagnostics.md) |
| Data is old | The path through the gateway is broken | Check whether other systems have the same problem |
| The score is gray, with a number | There's a connection problem, so the score is **old** | Don't trust it. Check the system itself |
| A blue dash instead of a score | The system was added recently | Wait for its first data |
| The score dropped | A new health issue | Open **Monitor > Health Issues**, and read the recommended fix |
| An alert won't go away | Alerts are cleared **on the system itself** | Clear it there, once the cause is fixed |
| VMware, Connectrix or PowerSwitch data is missing | The Collector is down, out of date, or can't sign in | Check **Admin > Collectors**. Updates are in **Manage > System Updates > Collector** |

## Emails and webhooks

| Problem | Likely cause | What to do |
|---|---|---|
| Someone gets no emails | Each person chooses their own, or a daily limit or spam filter stops them | They check **Admin > Settings > Notifications**, and their spam folder |
| Emails for one system are missing | That person's filter leaves it out | They check **Admin > Settings > Sites and Systems** |
| Only big problems are emailed | By default you're told about issues that lower the score by 30 points or more | Change the impact level |
| The webhook isn't delivered | The address can't be reached, or the receiver refuses it | Read the delivery list on the **Integrations** page, then use **Redeliver** |
| The receiver says 401 | The sign-in setting or the secret is wrong | Check **Server Authentication** and the secret on both sides |

**Test Webhook** sends an empty (NULL) message, so your receiver must cope with one. After you fix it, wait for a real event before you call it working.

## API

| Problem | Likely cause | What to do |
|---|---|---|
| 401 | The token is over **1 hour** old, or the key is over **1 year** old | Get a new token, or make a new key |
| You can't change anything | The API **only reads** | Make changes on the storage system |
| An address gives 404 | It came from an old example | Use [Dell's API reference](https://developer.dell.com/apis/products/analytics/cloudiq) |

These facts come from Dell's white paper H15691.13 (September 2026).

## Verify resolution

- The Last Contact Time is recent, and after the fix
- The person who missed an alert has received a new one
- The storage system itself has no open faults you didn't know about

## See also

- [Diagnostics](diagnostics.md)
- [Known Issues](known-issues.md)
- [Vendor Support](../vendor-support/index.md)
- [Health Checks](../operations/health-checks.md)
- [Dell AIOps — Overview](../index.md)
