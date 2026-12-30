---
tags:
  - confluence
  - operations
description: "Everyday Confluence tasks: spaces, pages, permissions, archiving, trash and old versions, people, search index, node restarts and apps."
---
# Confluence — Procedures

<div class="kb-summary">
Daily tasks in Confluence, step by step.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
a: "Spaces and\npages"
b: "People and\nrights"
c: "Clean-up"
d: "Servers"
a -> b
b -> c
c -> d
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** it depends on the task: page, space or system administrator
- **Changes:** pages, rights or services. Each task says what can be lost
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

Menu names are from Data Center. *Space tools* is at the bottom of the left side.

## Spaces and Pages

### Create a Space

1. **Spaces > Create space**. Choose a template, a name and a short key. **You can't easily change the key later**
2. Write on the home page: what is here, who owns it, whom to ask
3. **Space tools > Permissions**: give rights to groups. Remove what you don't need
4. Sign in as a normal person, and check what they see

### Move or Copy Pages

- **Page > … > Move.** The pages below move too
- In another space, the page gets the rights of **that** space. Check who can see it now
- A **copy** has no page restrictions. A secret page may become open

### Get an Old Version Back

**Page > … > Page history**, compare, and select **Restore**. The version from today stays in the history.

### Get a Deleted Page Back

**Space tools > Content tools > Trash > Restore.** You need to be space administrator. If someone *purged* it, only a backup helps.

### Export

**Page > … > Export to PDF** or **Word**. For a whole space: **Space tools > Content tools > Export**.

!!! warning "An export has no locks"
    Everybody who gets the file can read all of it.

### Archive a Space

**Space tools > Overview > Edit space details > Status: Archived.** Pages stay and links work, but search shows them only if you ask for archived spaces. You can undo it.

Archive first. Delete only if the owner agrees in writing, and after a [backup of the space](../backup-restore/index.md#restore-one-space).

## People and Rights

### Give Access to a Space

1. Find the group that has this right already: **Space tools > Permissions**
2. Put the person into the group, best in your directory (AD or LDAP)
3. Don't give rights to one person directly. Nobody will remember them

### Why Can't They See It?

**Space tools > Permissions > Inspect permissions.** Enter the name, and also the page if only one page is the problem. It shows the reason: the space, a group, or a restriction.

### Someone Leaves

1. Turn off the account in your directory. If it's a Confluence account: **User management > Disable**
2. Find what they own: spaces, tokens, webhooks
3. **Don't delete the account.** Their pages keep their name if you only disable it. Deleting makes them anonymous for ever. Do it only if the law or the person asks for it

Source: [delete or disable](https://confluence.atlassian.com/doc/delete-or-disable-users-138318.html).

## Clean-Up

### Old Pages

[old-pages.sh](../scripts/index.md#old-pages) makes a list. The owner decides, and only then the pages go to the trash.

### Old Versions and Trash

**General Configuration > Retention rules.** Confluence then deletes old versions and old trash by itself.

!!! danger "This can't be undone"
    Old versions and purged pages are gone for good. Ask your legal and audit teams how long you must keep them. Set an exemption for those spaces **first**. Then start with a long time, such as three years.

By default, Confluence keeps everything. Source: [retention rules](https://confluence.atlassian.com/doc/set-retention-rules-to-delete-unwanted-data-1108681072.html).

## Servers

### Restart One Node

1. Take the node out of the load balancer. Wait until people are gone
2. Restart, and wait for `RUNNING`:

    ```bash
    sudo /etc/init.d/confluence stop
    sudo /etc/init.d/confluence start
    curl -s http://localhost:8090/status
    ```

3. Look at **General Configuration > Clustering**. All nodes must be there
4. Put it back into the load balancer. Only then go on with the next node

### Read-Only Mode

**General Configuration > Maintenance > Read-only mode.** People can read but not change. Jobs, apps and administrators can still write, so it doesn't replace a stop before an upgrade.

### Rebuild the Search Index

First check if you need it: [Search doesn't find a page](../../troubleshooting/common-issues/index.md#search-doesnt-find-a-page).

| Type | Effect while it runs |
|---|---|
| **Spaces reindex** | Search doesn't work for these spaces, on all nodes |
| **Site reindex** | Search doesn't work on this node. Take it out of the load balancer first. The other nodes get the new index at the end |

1. Check that the local and the shared home have enough free space for one more copy of the index
2. **General Configuration > Content Indexing**. Choose spaces first. Use the whole site only if that didn't help
3. Do it in the evening. It can take hours

!!! danger "Don't delete the index folder"
    The old page told you to delete it in the shared home. It isn't there. Each node has its own in the local home, and the button does the work safely.

Source: [index administration](https://confluence.atlassian.com/doc/content-index-administration-148844.html).

### Install or Update an App

1. Who makes it, what may it do, and does it work with your version?
2. Try it on the test system
3. **Manage apps**: install or update. Look at the log for errors
4. If it breaks something, **disable** it. Uninstall can delete its data

## Verify

- After a change of rights: sign in as a normal person, or use **Inspect permissions**
- After work on a server: run [check-confluence.sh](../scripts/index.md#check-confluence)
- **General Configuration > Audit log** shows who changed what

## See also

- [Access Control](../../security/access-control/index.md)
- [CLI Reference](../cli-reference/index.md)
- [FAQ](../faq.md)
