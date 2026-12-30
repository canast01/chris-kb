---
tags:
  - jira
  - operations
  - procedures
search:
  boost: 1.5
description: "Everyday Jira tasks: tickets, epics, bulk changes, sprints, boards, reports, people, projects, workflows and index."
---
# Jira — Procedures

<div class="kb-summary">
Everyday Jira tasks, for teams and for admins.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
e: "Epic\nbig goal"
s: "Story, task or bug\na few days"
t: "Sub-task\none step"
p: "Sprint\n1 to 4 weeks"
e -> s
s -> t
p -> s: "plans"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a normal account for team tasks. Admin tasks say so
- **Changes:** see each task. Changes to shared settings hit **all** projects that use them
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

The steps use the web pages of Data Center. Names in Cloud differ a little. For the API, see [CLI Reference](../cli-reference/index.md).

## For Teams

### Write a Good Ticket

| Part | Example |
|---|---|
| Summary | *Restore test for the order database* |
| Why | *We never tested it. The audit is in March* |
| Done when | *Restored on the test server, time written down, two people checked it* |

Never put passwords, keys or customer data in a ticket. Many people can read it, and deleting it from the history is hard.

### Split Big Work

If a story doesn't fit in a sprint, split it: by step, by type of data, by role, or *simple case first*. Each part should be useful alone.

- **Epic to story:** Data Center uses the field *Epic Link*. Cloud uses *Parent*
- **Links:** *blocks*, *duplicates*, *relates to*. Use **More > Link**

### Change Many Tickets

1. Search for them, and **check the number**
2. **Tools > Bulk Change**
3. Choose the tickets and the change
4. Turn off **Send mail for this update**, unless people need it
5. Read the last page before you confirm

!!! warning "There's no undo"
    Try it with two tickets first. To move many tickets with a preview, use [bulk-transition.sh](../scripts/index.md#move-many-tickets).

### Run a Sprint

| Step | Where | Think of |
|---|---|---|
| Plan | **Backlog > Create sprint**, drag tickets in | Take as much as you finished in the last three sprints |
| Start | **Start sprint** | Set the goal and dates. Later additions show as *scope change* |
| End | **Complete sprint** | Decide where open tickets go. Don't move them on without a talk |

### Read the Reports

| Report | Shows | Warning sign |
|---|---|---|
| Burndown | Work left in the sprint | Flat, then a cliff on the last day |
| Velocity | Points finished per sprint | Don't compare teams with it |
| Sprint report | What was done, and what was added | Many additions |
| Cumulative flow | Tickets per status | One band gets wider: work waits there |

Old pages here used addresses with `greenhopper/1.0` to get these numbers. They're private, and Atlassian can change them at any time. Use the [public Agile API](../cli-reference/index.md#boards-and-sprints).

## For Admins

### Add or Remove a Person

If people come from a directory, do it **there**, not in Jira.

**Add:** User management > Users > Create user. Then add the person to a **group**, not to single projects.

**Remove:**

1. Turn off the account in the directory. For a local account: **Edit > Active** off. **Don't delete it.** The history needs the name
2. Look for their open tickets: `assignee = <name> AND resolution = Unresolved`
3. Look for filters, boards, automation rules and [tokens](../../security/authentication/index.md#personal-access-tokens) that belong to them. A rule can stop when its owner leaves
4. If they must be forgotten by law: **Anonymize**. This can't be undone

### Create a Project

1. **Projects > Create project**, with a [good key](../../architecture/design-standards/index.md#projects)
2. Use **Create with shared configuration**, and choose your standard project. Otherwise Jira makes new schemes each time
3. Put groups in the project roles: **Project settings > Users and roles**
4. Check with a normal account what people can see

### Close a Project

**Project settings > Archive project** hides it and takes it out of the index. That makes Jira faster. You can restore it, and then you need a re-index of the project.

Don't delete projects. It removes all tickets and attachments, and only a backup brings them back.

### Change a Workflow

!!! warning "Look at the Projects column first"
    One workflow can belong to many projects.

1. **Issues > Workflows**, and **copy** the workflow. That's your way back
2. Edit it. Jira makes a draft, and nothing changes yet
3. If you remove a status, find out how many tickets are in it
4. Test it in a test project
5. **Publish draft**, and let Jira save a backup copy

Common steps: *set Resolution* when it ends, *clear Resolution* when it opens again.

### Build the Index Again

Needed after a restore, some upgrades and field changes. Jira then shows a message.

| Site | Do this |
|---|---|
| Cluster | Take one node out of the load balancer. On that node: **System > Indexing > Full re-index**. Then put it back. The others get the new index from it |
| One node | **Full re-index** is faster, but **locks Jira**. *Background re-index* lets people work, but is slow |
| One project only | **Project settings > Re-index project** |

Never delete index files by hand while Jira runs.

### Show a Message to Everyone

**System > Announcement banner.** Use it before maintenance. It accepts HTML, so paste only your own text. Remove it afterwards.

## Verify

- Open one changed ticket, and look at its **History**
- Check a changed setting with a **normal** account, not as an admin
- Write down what you changed, and why

## See also

- [CLI Reference](../cli-reference/index.md)
- [Access Control](../../security/access-control/index.md)
- [Architecture Standards](../../architecture/design-standards/index.md)
