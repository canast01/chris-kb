---
tags:
  - san
  - security
description: "Cisco DCNM 11.x roles for SAN, how to add local users, and how to limit each one to certain fabrics."
---
# Cisco DCNM — Access Control

<div class="kb-summary">
The DCNM roles for SAN, how to add local users, and how to limit each one to certain fabrics.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
q1: "Does the person only look?" {shape: diamond}
op: "network-operator"
q2: "Do they manage the SAN?" {shape: diamond}
sa: "san-network-admin"
no: "Ask what they need"
lim: "Limit them to their fabrics"
q1 -> op: "Yes"
q1 -> q2: "No"
q2 -> sa: "Yes"
q2 -> no: "No"
op -> lim
sa -> lim
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **There are no more fixes or security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md), and use this page only until then.

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.x guides. Nothing here was run on a real DCNM server.

## Before you begin

- **Access:** a DCNM administrator
- **Storage traffic:** DCNM isn't in the storage path. If it stops, hosts keep their storage
- **Changes:** get approval, and agree on a time, before you change anything

## The Roles

Each user has **one** role. These are the ones that matter for SAN:

| Role | What it's for |
|---|---|
| **network-operator** | General operator role. Use it for people who only need to look |
| **san-network-admin** or **san-admin** | Manage SAN features |
| **global-admin** | Manage both LAN and SAN |
| **network-admin** | Cisco's table describes it as LAN administration, but its other guides use it for full access. Treat it as **full access** |

See [Cisco's full list](https://www.cisco.com/c/en/us/td/docs/switches/datacenter/sw/11_x/fundamentals/cisco_dcnm_fundamentals_guide_11/cisco_dcnm_user_roles.html). Test a role with a trial user before you give it to people.

## Add a Local User

1. Go to **Administration > Management Users > Local**
2. Choose **Add User**
3. Enter the name, role and password, then choose **Add**

User names are case sensitive. `guest` is a reserved name.

Give each person their own account. Don't share one, because the logs then can't show who made a change.

## Limit a User to Some Fabrics

1. Go to **Administration > Management Users > Local**
2. Select the user, and choose **User Access**
3. Choose the fabrics or groups, then **Apply**

## Accounts for Tools

- Give each tool its own account, with the lowest role that works
- Keep its password in your password vault, not in a script
- DCNM also has an account **on each switch**. Limit where it can be used from, and remove it when you [retire DCNM](../operations/install-upgrade.md#retire-dcnm)

## Verify

- A user with `network-operator` can't change zoning
- A limited user only sees their own fabrics
- Nobody has an account that they no longer need

## See also

- [Cisco DCNM — Authentication](authentication.md)
- [Cisco DCNM — Hardening](hardening.md)
