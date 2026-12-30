---
tags:
  - san
  - security
description: "The seven roles of Nexus Dashboard 4.3.1, security domains, local users and the audit log. Who may do what, and who did what."
---
# Cisco Nexus Dashboard — Access Control

<div class="kb-summary">
Who may do what, and who did what.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: right
u: "Person"
g: "Group"
r: "Role:\nwhat"
d: "Security domain:\nwhich fabrics"
u -> g
g -> r
g -> d
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** a Super Administrator
- **Changes:** tell people before you take rights away
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

## The Roles

| Role | Value | What it can do |
|---|---|---|
| Super Administrator | `super-admin` | Everything, also backup and restore |
| Fabric Administrator | `fabric-admin` | Manage fabrics, and update switches |
| Device Upgrade Administrator | `device-upg-admin` | Only update switches. It can also restart them |
| Designer | `designer` | Prepare changes, but not send them to the switches |
| Approver | `approver` | Approve or refuse changes, if change control is on |
| Support Engineer | `support-engineer` | Collect support files, make backups |
| **Observer** | `observer` | Look |

The value is what your sign-in server sends to Nexus Dashboard.

**Who gets what** (our suggestion):

| Person | Role |
|---|---|
| Most people, and monitoring | Observer |
| Storage team | Fabric Administrator, only for their fabrics |
| Two or three people | Super Administrator |

## Which Fabrics?

A **security domain** is a group of fabrics. A person with a role in one domain can't change fabrics in another. The domain `all` means every fabric, so give it only to a few people.

From 4.2.1, there are also **tenant domains**, for logical parts of ACI and VXLAN networks. SAN teams rarely need them.

## Add a Local User

Use this only when your directory can't do it, for example for a script.

1. **Admin > Users and Security > Users > Create local user**
2. Enter a user ID and a first password
3. Choose the security domain and role
4. By default, the person must change the password at the first sign-in

## Two People for Each Change

With **change control**, one person prepares a change and another approves it. See [Change control](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/using-change-control-rollback.html). The guide describes it for LAN fabrics, so check whether your SAN fabric has it. If it doesn't, let a second person read the [Zoneset Differences](../operations/procedures.md#add-a-zone) page with you.

## Who Did What?

**Admin > History and Logs** shows the time, person, object and action. It's always on.

- **Send it to another system**, so that an attacker can't delete it: turn on **Enable audit logs streaming** in the history and logs settings
- Set how many months to keep it
- Changes made directly on a switch aren't in it. Collect the logs of the switches as well

More: [History and logs](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/reviewing-history-and-logs.html).

## Verify

- Sign in as an Observer, and try to change a zone. It must fail
- No one has Super Administrator without a reason
- Every quarter, a manager checks the list

## See also

- [Authentication](authentication.md)
- [Hardening](hardening.md)
- [Cisco MDS — Security](../../mds/security/index.md)
