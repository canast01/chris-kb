---
tags:
  - servicenow
  - security
description: "ServiceNow access control: roles through groups, how ACLs are checked, create and test a rule, find problems, and review administrators regularly."
---
# ServiceNow Access Control

<div class="kb-summary">
Roles say what somebody may do. Access rules (ACLs) check it on every table and field, no matter whether through a form, a list or a program.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

u: "Person"
g: "Group"
r: "Role"
t: "Rule for\nthe table"
f: "Rule for\nthe field"
d: "Data"

u -> g -> r -> t -> f -> d
```

## Before you begin

- To change ACLs, you need `security_admin`. Even administrators have to **elevate** to it: click your picture → **Elevate role**. It ends when you sign out.
- Build and test it in development, then move it with an update set.

## Roles

- Give roles **to groups**, people to groups. Never give a role to a person directly: nobody finds it later.
- Best: groups come from the identity provider, so somebody who changes department loses the rights automatically.

| Role | May |
|---|---|
| No role | Order from the portal, see their own tickets |
| `itil` | Work on incidents, changes, problems |
| `itil_admin` | Also delete some of it |
| `change_manager`, `problem_manager` | Control the process |
| `admin` | Almost everything |
| `security_admin` | Also change ACLs and security settings |

Roles can contain others. Look at *Contains Roles* before you give one away. Many roles also cost a license.

## How a rule is checked

1. **First the table, then the field.** Both must allow it.
2. ServiceNow looks from exact to general.
    - Tables: `incident`, then the parent `task`, then `*`.
    - Fields: `incident.number`, `task.number`, `*.number`, then `incident.*`, `task.*`, `*.*`.
3. For a rule to be passed, **everything** in it must be right: role, condition **and** script.
4. Several rules for the same thing: one that allows it is enough.
5. **Deny Unless** rules are checked first. If one of them isn't passed, access is denied, no matter what the others say.

If a new table has no rule of its own, only administrators have access by default.

## Create a rule

Example: only HR may see the field *Private phone*.

1. Elevate to `security_admin`.
2. **System Security** → **Access Control (ACL)** → **New**.
3. *Type* `record`, *Operation* `read`, *Name* `sys_user` and the field.
4. *Requires role*: the HR role.
5. *Admin overrides*: should administrators see it too?
6. Do the same for `write`. **Each operation needs its own rule.**

Use roles and conditions first. A script is slower and more difficult to check. If one is needed:

```javascript
// Only the person for whom it was ordered. Roles are above, in the role list
answer = current.requested_for == gs.getUserID();
```

## Test

- **Impersonate user:** see the page like somebody else. Test with a person who **should** see it and one who **shouldn't**.
- Test it also **through the API** with a service account. Hidden in a form doesn't mean protected.
- *Access Analyzer*: shows what a user, group or role may do.
- *Debug Security Rules*: shows each checked rule at the bottom of the page.

| Problem | Usual cause |
|---|---|
| Nobody sees a new table | No rule for the table |
| Field rule has no effect | The rule for the table already denies it |
| Works in the list, not in the form | Condition or script depends on the form |
| Suddenly nobody has access | The role in the rule no longer exists. **Access Management** → **Access Findings** |
| *Number of rows removed by Security constraints* | Correct: the rows are there, but this person may not see them |

## Review every three months

Who's an administrator? In the list `sys_user_has_role.list`, with these conditions:

```text
Role is admin   AND   User.Active is true
Also: security_admin, user_admin, impersonator
```

- [ ] Is each person still in this task? Two to five administrators are enough for most companies
- [ ] No shared accounts, no integration with `admin`
- [ ] Accounts not used for 90 days: lock them
- [ ] Roles given directly, not through a group: *Inherited* is `false`
- [ ] Persons who left: active in ServiceNow, but not in the directory?

Temporary administrator rights are better given by your identity system, for example with *Privileged Identity Management* on the group. Then nobody has to remember to remove them.

## Verify

- [ ] Allowed person sees it, not allowed person doesn't, in the form, list **and** through the API
- [ ] Reports and exports show the same
- [ ] Rule is in the update set and described

## Sources

- [Access control lists](https://www.servicenow.com/docs/r/platform-security/access-control/exploring-access-control-list.html)
- [Create an ACL](https://www.servicenow.com/docs/r/platform-security/access-control/t_CreateAnACLRule.html)
- [Deny-Unless](https://www.servicenow.com/docs/r/platform-security/access-control/acl-denial-behavior.html)
- [Troubleshooting](https://www.servicenow.com/docs/r/platform-security/access-control/r_ACLTroubleshoot.html)

## See also

- [ServiceNow Authentication](../authentication/index.md)
- [ServiceNow Hardening](../hardening/index.md)
