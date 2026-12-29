---
tags:
  - security
description: "Decide who can see, use and change passwords in CyberArk: Safe rights, the Master Policy, dual control, admin groups, the Master user and reviews."
---
# CyberArk — Access Control

<div class="kb-summary">
Who can see, use and change passwords, and who must approve it.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: right
u: "Person"
g: "Group in\nActive Directory"
s: "Rights on\nthe Safe"
m: "Master Policy\n(rules for all)"
a: "Account"
u -> g -> s -> m -> a
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

## Before you begin

- **Access:** *Manage Safe Members* on the Safe. For the Master Policy, a member of *Vault Admins*
- **Changes:** a change in the Master Policy is for **every** account at once. Test it with an exception for one platform first
- **Names:** replace anything in `<angle_brackets>` with your own value

## Rights on a Safe

| Right | The person can |
|---|---|
| **List accounts** | See that the account exists |
| **Use accounts** | Connect through the PSM **without seeing the password** |
| **Retrieve accounts** | See and copy the password |
| **Add accounts** | Add new ones |
| **Initiate CPM password management operations** | Start Verify, Change and Reconcile |
| **Manage Safe members** | Give rights to others. **This is as strong as all other rights together** |
| **Confirm requests** | Approve a request |
| **Access Safe without confirmation** | Skip the approval |

Good starting point:

| Group | List | Use | Retrieve | Others |
|---|---|---|---|---|
| Admins of the system | Yes | Yes | **No** | |
| Approvers | Yes | No | No | Confirm requests |
| Safe owner | Yes | No | No | Manage Safe members |
| Auditors | Yes | No | No | View audit log, view Safe members |

- Give rights to **groups**, and never to single people
- If people only have *Use*, nobody can take a password with them when they leave
- An approver shouldn't be able to approve their own request
- Give *Access Safe without confirmation* only to emergency users, and raise an alert when it's used

## The Master Policy

**Policies > Master Policy** has the rules for all accounts. These are the vendor's defaults:

| Rule | Default | Think about |
|---|---|---|
| Two people: someone must approve (*dual control*) | Off | **On** for the most important systems |
| Only one person at a time (*check-out*) | Off | On, if you must know who used a shared account |
| New password after each use (*one-time*) | Off | On, where people can see the password |
| Change passwords | Every 90 days | Your own rule |
| Verify passwords | Every 7 days | Keep it |
| Sessions must go through the PSM | **Off** | **On.** Without it, there's nothing to record |
| Record sessions | On | Keep it. It only works for sessions through the PSM |

For some platforms, you can make an *exception*. Write down why, and look at the exceptions every three months.

## Administrators

| User or group | Can | Look after it |
|---|---|---|
| *Vault Admins* | Manage most Safes | As few people as possible, with MFA. Use the PSM for their work too |
| `Administrator` | Set up the Vault | Not for daily work. The password is in a physical safe |
| `Master` | Open **everything** | Needs the Master key. Only for emergencies, with two people |
| *Auditors* | See logs and lists, but no passwords | For your audit team |
| *Backup Users*, *DR Users* | Copy all Safes | Only for the tools. The data is encrypted |

- CyberArk administrators don't need to see the passwords of others. If they add themselves to a Safe, an alert should tell someone
- Send the logs to a system that they **can't** change

## Emergency Access

If CyberArk is down, you still need some passwords: hypervisor, network, domain, and CyberArk itself.

1. Put them in a physical safe, or a second system that works without CyberArk.
2. Two people must be needed to open it.
3. After each use, change the password.
4. Test it once a year.

## Review

Every three months:

- Who has *Retrieve*? Do they still need it?
- Who has *Manage Safe members* or *Access Safe without confirmation*?
- Are there single people instead of groups?
- Who is in *Vault Admins*?
- Which Safes have no owner any more?

This [script](../../operations/scripts/index.md#who-has-access) makes the list. It only shows Safes that its user can see.

## Verify

- A person outside the group doesn't see the account
- A person with only *Use* can connect, but has no button to show the password
- A request must be approved by **another** person
- Your SIEM shows an alert when `Administrator` signs in

## See also

- [Authentication](../authentication/index.md)
- [Vendor: Safe permissions](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/safes-add-a-safe-member.htm)
- [Vendor: the Master Policy](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/the-master-policy.htm)
