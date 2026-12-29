---
tags:
  - security
description: "Who may do what in Venafi: system roles, permissions on folders, locked policies, approvals, service accounts and a regular access review."
---
# Venafi — Access Control

<div class="kb-summary">
Who may do what in Venafi: roles for the system, and permissions on folders.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: down
p: "Policy folder"
a: "Team A folder"
b: "Team B folder"
ca: "Certificates of A"
cb: "Certificates of B"
p -> a: "rights go down"
p -> b: "rights go down"
a -> ca
b -> cb
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- **Access:** *Admin* rights on the folder, or *Master Admin*
- **Changes:** new rights on a high folder count for everything below it
- **Names:** replace anything in `<angle_brackets>` with your own value

## System Roles

| Role | What it can do |
|---|---|
| **Master Admin** | **Everything**, and it can read all private keys. Give it to as few people as possible |
| Access Management Admin | Manages users and access |
| Auditor | Only reads. **All other rights of this user are ignored** |
| Code Sign Manager Administrator | Manages code signing |
| Recycle Bin Administrator | Manages deleted objects |
| Schema Administrator | Changes the types of objects |

For the daily work there are **no** ready-made roles. You give *permissions* on folders.

## Permissions on Folders

| Permission | What it allows |
|---|---|
| View | See that it exists |
| Read | Read the details |
| Write | Change it. For a certificate also *Renew Now*, *Restart*, *Retry* and *Reset* |
| Create | Make new objects in the folder |
| Associate | Connect a certificate with a server |
| Revoke | Revoke a certificate, together with *Write* |
| Private Key Read | **Download private keys** |
| Private Key Write | Upload private keys |
| Manage Policy | Change the rules of the folder |
| Rename, Delete | Rename, move or delete |
| Admin | Give rights to others |

Rights go down to all folders below.

## Who Needs What?

This is our suggestion:

| Who | Permissions | Where |
|---|---|---|
| Team that requests certificates | View, Read, Write, Create | Its own folder |
| Same team, if it installs by hand | Also Private Key Read | Its own folder |
| Certificate team | All but Admin | The folders that it manages |
| Program, for example with `vcert` | View, Read, Write, Create, and if needed Revoke and Private Key Read | **One** folder |
| Monitoring | View, Read | What it must check |

- Give rights to **groups** from Active Directory, and not to single people
- Someone who asks for a certificate shouldn't approve it

## Rules on Folders

A folder can set a value, for example the CA or the key size:

- **Locked:** nobody below can change it. If two folders lock it, the higher one wins
- **Not locked:** it's only the default

Lock the CA, the smallest key size and the allowed domains. Before you lock something, check which certificates don't follow it. Their next renewal could fail.

## Approvals

With a *workflow*, a certificate waits until someone approves it. Use it for public certificates, wildcards and revoking.

- Have at least two approvers, or nothing works during a holiday
- If nobody is set, the *master administrator* must approve

!!! warning "Known issue in 26.2"
    Through the API, someone who **isn't** an approver can approve a request (number 75433). So give *Write* to few people, and check in the log who approved what.

## Review Every Three Months

1. Who has the role *Master Admin*, and does each person still need it?
2. Who has *Private Key Read* or *Admin* on a high folder?
3. Which accounts belong to people who left?
4. Which tokens exist, and which program uses each one?
5. Write down what you removed, and who approved the rest.

## See also

- [Authentication](../authentication/index.md)
- [Design standards](../../architecture/design-standards/index.md)
- [Vendor: roles](https://docs.venafi.com/Docs/current/TopNav/Content/Identity/c-identities-Roles-about.php)
- [Vendor: permissions](https://docs.venafi.com/Docs/current/TopNav/Content/Permissions/r_permissions-and-abilities.php)
