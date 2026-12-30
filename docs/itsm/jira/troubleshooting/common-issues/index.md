---
tags:
  - jira
  - troubleshooting
  - common-issues
search:
  boost: 1.5
description: "Fix common Jira problems: not starting, slow, missing search results, lost nodes, sign-in, mail, certificates, workflow and full disk."
---
# Jira — Common Issues

<div class="kb-summary">
Common Jira problems, and the safest first steps.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: down
q: "What do people see?"
a: "No page at all"
b: "Slow"
c: "Search is wrong"
d: "Can't sign in"
x1: "Jira doesn't start"
x2: "Jira is slow"
x3: "Search shows too little"
x4: "People can't sign in"
q -> a
q -> b
q -> c
q -> d
a -> x1
b -> x2
c -> x3
d -> x4
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** system admin, and a login on the nodes
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

**First, always:** What changed? Is it one person, one node or everyone? Save the log before you restart, because a restart can hide the cause.

```bash
sudo tail -200 /var/atlassian/application-data/jira/log/atlassian-jira.log
sudo tail -200 /opt/atlassian/jira/logs/catalina.out
```

## Jira Doesn't Start

| In the log or on the page | Meaning | Do |
|---|---|---|
| `Connection refused` to the database | The database is off or blocked | `nc -zv <database> 5432`. Repair the database, then start Jira |
| `password authentication failed` | The password changed | Correct it in `dbconfig.xml` on each node |
| `locked` / `.jira-home.lock` | Another Jira may use this home folder | **First** check with `pgrep -af java` that none runs. Two on one folder destroy data |
| `Address already in use` | Something uses 8080 or 8005 | `sudo ss -ltnp` |
| `UnsupportedClassVersionError` | Wrong Java | 11.3 needs Java 21, and 12.0 needs 25 |
| `No space left on device` | The disk is full | See [below](#the-disk-is-full) |
| `Permission denied` | Files belong to root | Someone started Jira as root. Give the home folder back to `jira` |

## Jira Is Slow

1. One node or all? Compare in **System > Clustering**
2. Did it start after an app, an upgrade or a new script? Look at that first
3. Look at the server: `top`, `df -h`, `free -h`
4. Look at the database: long queries, and [connections](../../operations/health-checks/index.md#run-this-routine)
5. Take [thread dumps](../diagnostics/index.md#thread-dumps) **while it's slow**

| Cause | Do |
|---|---|
| One script sends too many requests | Find it in the access log. Set a [rate limit](../../security/hardening/index.md#6-limit-scripts) |
| A board or filter reads everything | Limit it: `AND (statusCategory != Done OR updated >= -14d)` |
| `OutOfMemoryError` | Take a heap dump, and find the cause. More memory often only delays it |
| `Timeout waiting for idle object` or no free connection | Look for slow queries first. Then maybe raise `pool-max-size` in `dbconfig.xml`. The database must allow all nodes together |
| Many custom fields | See [Standards](../../architecture/design-standards/index.md#custom-fields) |

!!! danger "Don't end all database sessions"
    An old page here ended every session older than 10 minutes. That can break running work. Find the **one** bad query, and ask the database admin.

## Search Shows Too Little

The ticket opens by its address, but search doesn't find it.

1. Can the person see it with their rights? Try as an admin
2. Compare the numbers: [check-jira.sh](../../operations/scripts/index.md#check-jira)
3. One project only? **Project settings > Re-index project**
4. All? [Build the index again](../../operations/procedures/index.md#build-the-index-again)
5. If it comes back, look for a full disk, or a local home on NFS

If Jira doesn't start because of a broken index: stop **this node**, **rename** the folder `<local_home>/caches/indexesV2` and start it. Other nodes or a full re-index give it a new one. Don't delete the old one until all is well.

## A Node Is Missing

*No heartbeat* in **System > Clustering**:

1. Does Jira run there? `curl -s http://localhost:8080/status`
2. Can it reach the database and the shared home?
3. Is the clock right? `timedatectl`
4. Do people see **different data** on different nodes? Then test ports 40001 and 40011 **both ways**
5. Restart only this node, outside the load balancer

## People Can't Sign In

| Who | Look at |
|---|---|
| One person | Is the account active, and in the right group? CAPTCHA? Then reset the failed logins in **User management** |
| All, with single sign-on | Certificate ended? Clock wrong? Service down? Use the [emergency way](../../security/authentication/index.md#emergency-access) |
| All, from the directory | **User Directories > Test**. Password of the service account ended? |
| Some, after a change in the directory | Did they move out of the searched folder or group? |

Test the directory from a node. `-W` asks for the password:

```bash
ldapsearch -H ldaps://<directory>:636 -D '<service_account_dn>' -W -b '<base_dn>' '(sAMAccountName=<user>)' cn memberOf
```

## No Mail

1. **System > Outgoing Mail**: is it on? Send a test mail
2. **System > Mail queue**: do mails wait, or have an error?
3. `nc -zv <mail_server> 587` from each node
4. One person only? Check spam, their settings, and the notification scheme. Jira normally doesn't mail you about **your own** changes

If thousands of old mails wait, think before you send them all.

## `PKIX path building failed`

Jira doesn't trust a certificate. Often after an upgrade, because the new Java lost your own authority. See [Encryption](../../security/encryption/index.md#certificates-that-jira-must-trust). Don't turn off the check.

## A Button in the Workflow Is Missing

The person lacks a right, or a condition isn't met. Admins see why with the **Permission helper** and in the workflow under *Conditions*. *It appears, but fails:* a required field is empty, or an app of a workflow step is off.

## The Disk Is Full

```bash
sudo du -xhd2 /var/atlassian/application-data/jira | sort -h | tail -15
sudo du -xhd1 /opt/atlassian/jira | sort -h | tail
```

- Safe to move away: old logs, old files in `export`, old heap dumps
- **Never delete** `data`, `keys` or `plugins`
- Afterwards, restart the node and check the index. A full disk can damage it

## Verify

- The person who reported it says that it works
- No new errors in the log for 15 minutes
- [check-jira.sh](../../operations/scripts/index.md#check-jira) shows no problem

## See also

- [Diagnostics](../diagnostics/index.md)
- [Known Issues](../known-issues.md)
- [Escalation](../escalation/index.md)
