---
tags:
  - jira
  - security
  - permissions
description: "Set up Jira groups, roles, permission schemes and security levels, and find people who can see or change too much."
---
# Jira — Access Control

<div class="kb-summary">
Decide who can see and change what in Jira, and check it.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
p: "Person"
g: "Group"
r: "Project role"
s: "Permission\nscheme"
x: "Project"
p -> g
g -> r
r -> s
s -> x: "can see, can edit"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** Jira admin. For global permissions: system admin
- **Changes:** a scheme can belong to many projects. A change hits all of them **at once**
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

## The Four Layers

| Layer | Question | Where |
|---|---|---|
| Application access | Who may sign in, and uses a license? | **Applications > Application access** |
| Global permission | Who is an admin? Who can do bulk changes? | **System > Global permissions** |
| Permission scheme | What can people do in a project? | **Issues > Permission schemes** |
| Security level | Who sees **one** ticket? | **Issues > Issue security schemes** |

## Admins

| Right | Can | Give it to |
|---|---|---|
| **System admin** | Everything, also apps, mail server, directories and backups | 2 to 4 people |
| **Jira admin** | Projects, schemes, workflows, people | The people who run Jira each day |
| **Project admin** | One project | The team's own people |

**A system admin can install an app, and an app can run any code on the server.** So this right is worth as much as root. Use a second account for it, not the one for daily work.

## Set Up a Project

1. In the scheme, give rights to **roles**, never to single people
2. In each project, put **groups** in the roles
3. Test with a normal account

| Right | Developers | Users | Project admin |
|---|---|---|---|
| Browse projects | Yes | Yes | Yes |
| Create tickets, comment | Yes | Yes | Yes |
| Edit, move, assign | Yes | No | Yes |
| Delete tickets | No | No | Only if needed |
| Administer project | No | No | Yes |

This is an example. Start with less, and add what people really miss.

!!! danger "Two names that open more than you think"
    - **Anyone** / *Anyone on the web*: people **without** an account
    - **Any logged-in user**: everybody with an account, also suppliers and customers

    Look for both in **Browse projects**, in filters and in dashboards.

## Hide Single Tickets

For security problems or staff matters:

1. **Issues > Issue security schemes > Add**, and make a level such as *Security team*
2. Add the role or group. Add **Reporter**, if the person who wrote the ticket may see it
3. Connect the scheme to the project, and set a **default level**
4. Test it with an account that must **not** see the ticket

If your site has many hidden tickets, an own project is easier to control.

## Close Jira to the Public

- **System > General configuration > Mode:** *Private*, so that nobody can create an own account
- **Sharing with anyone on the web:** *Off*. Old filters that are already public **stay public**. Change them by hand
- **Browse Users** global permission: never for *Anyone*. It would show names and e-mail addresses

See [Atlassian's guide](https://confluence.atlassian.com/adminjiraserver/control-anonymous-user-access-975034642.html).

## Check the Rights

Every three months:

```bash
export JIRA_URL=https://jira.example.com
export JIRA_TOKEN_FILE=~/.jira-token      # a file that only you can read: chmod 600
api() { curl -sSf -K <(printf 'header = "Authorization: Bearer %s"\n' "$(cat "$JIRA_TOKEN_FILE")") "$@"; }
```

```bash
# Who is an admin?
for G in jira-system-administrators jira-administrators; do
  echo "== $G"; api -G "$JIRA_URL/rest/api/2/group/member" --data-urlencode "groupname=$G" | jq -r '.values[].name, "last page: \(.isLast)"'
done

# Which schemes give rights to everybody?
api "$JIRA_URL/rest/api/2/permissionscheme?expand=permissions" \
  | jq -r '.permissionSchemes[] | .name as $n | .permissions[] | select(.holder.type == "anyone") | [$n, .permission] | @tsv' | sort
```

- `last page: false` means that there are more than you see. Ask again with `startAt`
- Your site may use other group names. Check **Global permissions**
- `anyone` covers people without an account. For *any logged-in user*, look at the scheme itself
- One person can't see a ticket? Use the **Permission helper** in **System**. It says which rule is missing

## Verify

- Open Jira in a private window without signing in. You must see only the sign-in page
- A normal account sees only its projects
- Look at **System > Audit log** for the last changes to rights

## See also

- [Authentication](../authentication/index.md)
- [Hardening](../hardening/index.md)
- [Procedures](../../operations/procedures/index.md)
