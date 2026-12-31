---
tags:
  - dell
description: "Dell AIOps lifecycle: what Dell updates, what you update (Collector, API credentials), and decommissioning a system."
---
# Dell AIOps Lifecycle

<div class="kb-summary">
Dell AIOps lifecycle: what Dell updates, what you update (Collector, API credentials), and decommissioning a system.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

```d2
direction: down
d: "Dell"
y: "You"
p: "Platform and new features"
c: "Collector updates"
k: "API credentials: replace every year"
r: "Roles: review every year"
s: "Systems: connect and remove"
d -> p: "does"
y -> c: "do"
y -> k: "do"
y -> r: "do"
y -> s: "do"
```

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691.13, September 2026) and the Dell AIOps Collector
Security Configuration Guide.

## Platform update model

Dell AIOps is SaaS on Dell Private Cloud. Dell rolls out new features; there is no version for you to upgrade. To see
what's new, click the new-features icon on the top menu bar. You can also try features in the Dell AIOps Simulator
(`https://aiops.dell.com/simulator`).

## Customer responsibilities

| Activity | Who | When |
|---|---|---|
| Platform features | Dell | Dell's schedule |
| Secure connect gateway on each system | You | Keep connectivity working; follow Dell's guidance for the gateway |
| Dell AIOps Collector updates | You | When **Manage > System Updates > Collector** lists a newer version |
| New system connectivity | You | When systems are added |
| API client credentials | You | Replace before they expire (one year) |
| Roles and site access review | You | At least yearly |

## Keep the gateway up to date

- Dell AIOps has no version for you to update, but the gateway does. See [Gateway operations](../../secure-connect-gateway/operations/index.md)
- **Don't update it in the middle of a connection problem.** You'd add a second change, and the cause would be harder to find
- After an update, check that every system has a new Last Contact Time

## Replace an API key

A key lasts **one year**, and the access tokens made with it last one hour. Your security policy may ask for a shorter time.

1. On the **Integrations** page, API tab, create a new key. A new key works after 5 to 10 minutes
2. Put the new client ID and secret in your vault
3. Restart or update the scripts that use it, and check that they really get data
4. **Only then** delete the old key

Use one key for each tool. If one leaks, you can remove it without breaking the others.

## Contracts

Dell AIOps comes with a valid ProSupport (or higher) contract. **When a system's contract expires, it's removed from the normal views.** The **Contract Expiration** tile on the Home page shows what has expired, and what will expire within a month or a quarter. Renew before the date, so you don't lose sight of a system.

## Back up what is yours

Dell runs the service and looks after its data, so there's nothing to back up in Dell AIOps itself. These parts are yours:

| Part | What to keep |
|---|---|
| Gateway | Its settings, and a backup made the way Dell's gateway guide describes. **A snapshot isn't a backup**, and long-lived snapshots slow the virtual machine down |
| Collector | Its settings: which vCenter and switches it reads, and with which accounts |
| Reports | A copy of any PDF or CSV you must keep. History in Dell AIOps goes back 2 years at most |
| Webhooks, tags and roles | A written list, so you can set them up again |
| API keys | In your vault, never in a file |

Data from the time a system was disconnected may be missing from the charts.

## API lifecycle

The REST API is read-only and versioned; this site's checked calls use version 1.1.0 of Dell's AIOps REST API guide.
When Dell changes or retires an endpoint:

1. Find every script and integration that uses it.
2. Move them to the replacement from Dell's API reference.
3. Test against a non-production tenant or with read-only checks first.

## Decommissioning a system

1. Close or hand over any open work for the system (health issues, tickets).
2. Turn off its connection to Dell (secure connect gateway or Collector) as described in the system's own guide.
3. Dell's paper doesn't describe removing a system in the Dell AIOps UI. If it stays listed, ask Dell support.
4. Update any webhook receivers, reports and Sites and Systems filters that named it.
