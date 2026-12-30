---
tags:
  - commvault
  - security
description: "Who may do what in Commvault: users, groups, roles, approval by a second person, and the audit trail."
---
# Commvault — Access Control

<div class="kb-summary">
Who may do what, and who did what.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
g: "AD group"
a: "Association"
r: "Role: what"
e: "Entity: where"
g -> a
a -> r
a -> e
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a CommCell administrator
- **Changes:** **this changes what people can do.** Test each change with a test user
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

## How It Works

Three things together make a right. Commvault calls this a **security association**:

- **Who:** a user or a group
- **What:** a role, which is a list of permissions
- **Where:** a server, a server group, a plan, or the whole CommCell

A role alone gives nothing. More: [Roles](https://documentation.commvault.com/11.44/commcell-console/roles_overview.html).

## Give a Group Rights

1. **Manage > Account > Security > Roles**. Take a ready role, or **Add role** with only what's needed
2. Open the server group or plan, and add the group with this role
3. Sign in as a test user from this group. Try what must work, **and what must not**

More: [Users, groups and roles](https://documentation.commvault.com/11.44/commcell-console/associating_or_disassociating_users_user_groups_and_roles.html), [make a group](https://documentation.commvault.com/11.44/software/creating_user_group.html).

## Who Gets What (Our Advice)

| Who | What | Where |
|---|---|---|
| Two or three people | Full administrator (the *master* group) | Everything |
| Backup operators | See jobs, start backups, restore | Everything |
| VMware team | Restore | Their VM groups |
| Security team | View, and approve. No changes | Everything |
| Scripts | View | Everything |

**Restore is a strong right.** Who can restore to another server can read all the data there. Give it only where it's needed.

**Nobody should work each day as a full administrator.** Give these people a second, normal account.

## A Second Person Must Approve

**Multi-person authorization** stops a single person, or one stolen account, from destroying backups.

1. Make a group of approvers, from **different teams**
2. **Manage > Account > Security > Multi person authorization**
3. Check which operations are on. Deleting and retiring servers is on by default
4. Test it: retire a test server, and see that the request waits

To switch an operation off, another administrator must agree. After 24 hours, it's on again by itself. More: [Why, and how](https://documentation.commvault.com/11.44/commcell-console/multi_person_authorization_to_minimize_insider_threat.html), [questions and answers](https://documentation.commvault.com/11.44/commcell-console/faq_for_multi_person_authorization.html), [more operations](https://documentation.commvault.com/11.44/software/additional_multi_person_authorization_operations.html).

!!! warning "Shorter retention isn't covered everywhere"
    By default, a second approval for shorter retention works only for *Air Gap Protect* copies. For all other copies, add the setting `nEnableDualAuthForReduceRetention`. See [Dual approval](https://documentation.commvault.com/11.44/software/dual_approval_for_retention_and_copy_configuration_changes.html).

## Who Did What?

**Monitor > Audit trail** shows the user, the time and the change. Commvault keeps critical and high entries for a year, medium ones for 8 months, low ones for 4 months by default. More: [Audit trail](https://documentation.commvault.com/11.44/software/audit_trail.html).

**Send it to your SIEM too.** Then an attacker can't remove it. See [Add a syslog server](../../architecture/integrations/index.md#add-a-syslog-server).

## Each Three Months

- [ ] Who is a full administrator? Is each one still needed?
- [ ] Remove people who left, and old tokens
- [ ] Do the approvers still work here?
- [ ] Look through the audit trail for deleted servers and changed plans

## See also

- [Authentication](../authentication/index.md)
- [Hardening](../hardening/index.md)
- [Procedures](../../operations/procedures/index.md)
