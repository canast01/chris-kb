---
tags:
  - confluence
  - security
  - permissions
description: "Set up Confluence permissions: global rights, space rights and page restrictions, administrators, anonymous access and a regular check."
---
# Confluence — Access Control

<div class="kb-summary">
Who may see and change what in Confluence, and how to check it.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
g: "1. May use\nConfluence"
s: "2. May see\nthe space"
p: "3. Not locked out\nof the page"
o: "Can read"
g -> s
s -> p
p -> o
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** space administrator for a space, Confluence administrator for the rest
- **Changes:** rights. A mistake can open secret pages or lock people out
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

## How the Rights Work Together

A person can read a page only if **all three** are true:

1. **Global permission:** they have *Can use*
2. **Space permission:** they, or one of their groups, have *View*
3. **Page restriction:** if the page, or **any page above it**, has a view restriction, they're on that list

| Rule | Example |
|---|---|
| Space permissions **add up** | In two groups? You have the rights of both. There's no "deny" |
| A restriction never **gives** a right | Someone on the list of a page still needs *View* for the space |
| *View* restrictions go **down** the tree | A locked page also locks the pages below |
| *Edit* restrictions **don't** | Pages below can still be changed |

Source: [permissions](https://confluence.atlassian.com/doc/permissions-and-restrictions-139557.html), [restrictions](https://confluence.atlassian.com/doc/page-restrictions-139414.html).

## Administrators

!!! danger "`confluence-administrators` can read everything"
    This group is special. Its members see **all pages, also restricted ones**, and have all admin rights. Keep it as small as you can.

- Give daily admin work to **another** group that has the global permission *Confluence Administrator*
- Each admin has two accounts: one for normal work, and one for admin work. No shared accounts
- Space administrators can **remove** restrictions in their space. So a restriction doesn't hide a page from them for good
- Keep one local account in this group for emergencies. See [Authentication](../authentication/index.md#emergency-access)

## Set Up a Space

**Space tools > Permissions**

| Group | View | Add pages, comments | Delete | Restrictions | Space admin |
|---|---|---|---|---|---|
| Everyone in the company | Yes | | | | |
| The team | Yes | Yes | Own | Yes | |
| Two owners | Yes | Yes | Yes | Yes | Yes |

- Give rights to groups, not to single people
- **Two** owners: one may be on holiday
- Confluence gives every new space some rights at the start. Set them in **General Configuration > Space permissions**, so nobody has to remember

## Restrict a Page

Select the lock at the top of the page.

- Always add **yourself and a second person** or group
- Use it rarely. If many pages in a space are locked, make a new space for them
- A **copy** of the page has no lock

## Anonymous Access

Anonymous means: no sign-in. Two things must both be on: *Can use* for anonymous people in **Global permissions**, and *View* in the space.

!!! warning "Is Confluence open to the internet? Then so is that space"
    If nobody needs it, turn it off in **Global permissions**. That closes all spaces at once.

[open-spaces.sh](../../operations/scripts/index.md#open-spaces) lists all open spaces.

## Why Can or Can't Someone See It?

**Space tools > Permissions > Inspect permissions.** Enter the name, and the page if needed. Select a symbol to see the reason.

## Check Every Three Months

| Question | Where |
|---|---|
| Who is in `confluence-administrators`? | Command below |
| Which spaces are open? | `open-spaces.sh` |
| Do rights go to single people? | **Space tools > Permissions > Users** |
| Do people who left still have an account? | Your directory, and **User management** |
| Which pages are locked? | **Space tools > Permissions > Restricted pages** |

```bash
api "$CONF_URL/rest/api/group/confluence-administrators/member?limit=200" | python3 -c '
import json, sys
for p in json.load(sys.stdin)["results"]: print(p.get("username"), "-", p.get("displayName"))'
```

First define `api` as in [CLI Reference](../../operations/cli-reference/index.md#sign-in-without-showing-the-token). This list doesn't show groups inside the group. Look there too.

## Cloud

The three steps are the same. But organization admins manage people and groups in [admin.atlassian.com](https://admin.atlassian.com/).

## Verify

- Sign in as a normal person: do you see only the right spaces?
- Open a locked page by its address, as someone who isn't on the list. It must not open
- Search for a word from that page. It must not appear

## See also

- [Authentication](../authentication/index.md)
- [Hardening](../hardening/index.md)
- [Procedures](../../operations/procedures/index.md#people-and-rights)
