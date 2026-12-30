---
tags:
  - confluence
  - troubleshooting
  - common-issues
search:
  boost: 1.5
description: "Fix common Confluence problems: not starting, slow, editor and Synchrony, missing search results, cluster panic, sign-in, mail and full disk."
---
# Confluence — Common Issues

<div class="kb-summary">
Common Confluence problems, and the safest first steps.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: down
q: "What do people see?"
a: "No page at all"
b: "Slow"
c: "The editor fails"
d: "Search is wrong"
x1: "Confluence doesn't start"
x2: "Confluence is slow"
x3: "The editor doesn't work"
x4: "Search doesn't find a page"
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
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** system administrator, and a login on the nodes
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

**First, always:** What changed? Is it one person, one node or everyone? Save the log before you restart, because a restart can hide the cause.

```bash
sudo tail -200 /var/atlassian/application-data/confluence/logs/atlassian-confluence.log
sudo tail -200 /opt/atlassian/confluence/logs/catalina.out
```

## Confluence Doesn't Start

| In the log or on the page | Meaning | Do |
|---|---|---|
| `Connection refused` to the database | The database is off or blocked | `nc -zv <database> 5432`. Repair the database, then start Confluence |
| `password authentication failed` | The password changed | Correct it in `confluence.cfg.xml` in every local home and in the shared home |
| It can't read its secrets | `keys/`, `secured/` or `secrets-config.yaml` is missing | Get them from the backup |
| `Address already in use` | Something uses 8090 or 8091 | `sudo ss -ltnp` |
| `UnsupportedClassVersionError` | Wrong Java | Confluence 11 needs Java 25 |
| `No space left on device` | The disk is full | See [below](#the-disk-is-full) |
| `Permission denied` | Files belong to root | Someone started Confluence as root. Give the home folder back to its user |
| The setup wizard appears | Confluence doesn't find its settings | **Stop. Don't go through the wizard.** Is the home folder mounted, and is `confluence.home` right? |

### An App Stops the Start

On a single server, start once without the apps that you installed:

```bash
sudo su <confluence_user> -s /bin/bash -c '<install>/bin/start-confluence.sh --disable-all-addons'
```

This counts only for this start. If it works, look for the app in the log, and update or disable it in **Manage apps**. Atlassian describes this for a single node only.

## Cluster Panic

Confluence stops, and the log says that *the database is being updated by an instance which is not part of the current cluster*.

**It means:** two Confluences use one database, but don't see each other. Confluence stops to protect your data.

1. **Is there a second Confluence that shouldn't be there?** Often it's a test copy that still uses the real database. Stop it **now**
2. Can the nodes reach each other? `nc -zv <other_node> 5801`, **both ways**
3. Do all nodes have the same list in `confluence.cluster.peers`, in `confluence.cfg.xml`?
4. With multicast: does the network allow it? A fixed list of addresses is easier
5. Stop all nodes. Repair the cause. Start **one** node, wait, then the next

Source: [cluster problems](https://confluence.atlassian.com/doc/data-center-troubleshooting-203618.html).

## A Node Is Missing

1. Does it run? `curl -s http://localhost:8090/status`
2. Is the shared home mounted? Is the disk full?
3. Is the clock right? `timedatectl`
4. Can the other nodes reach port 5801?
5. Restart only this node, outside the load balancer

## Confluence Is Slow

1. One node or all? One page or all?
2. Did it start after an app, an upgrade or a new script? Look at that first
3. Look at the server: `top`, `df -h`, `free -h`
4. Look at the database: [long queries](../diagnostics/index.md#database)
5. Take [thread dumps](../diagnostics/index.md#thread-dumps) **while it's slow**

| Cause | Do |
|---|---|
| One page with many macros | Split the page. Limit lists of Jira tickets |
| One script sends too many requests | Find it in the access log. Set a [rate limit](../../security/hardening/index.md#rate-limits) |
| `OutOfMemoryError` | See the next part |
| The database is slow | Ask the database admin. Don't change its settings by guessing |

### `OutOfMemoryError`

Restart the node. Then raise `-Xmx` in `<install>/bin/setenv.sh`, **1 to 2 GB at a time**, with whole numbers only. Leave memory for the system, Synchrony and the helper processes. If it comes back, take a [heap dump](../diagnostics/index.md#heap-dump) and find the cause.

## The Editor Doesn't Work

*Something went wrong*, or changes aren't saved together.

1. **Collaborative editing:** is Synchrony running? If not, look at `logs/atlassian-synchrony.log`, and select **Restart Synchrony**
2. Synchrony runs, but the editor fails: the **proxy** often is the cause. Does it let WebSockets through? Are `proxyName`, `proxyPort` and `scheme` in `server.xml` right?
3. Do people open Confluence by its real address, the *Server Base URL*? By IP address or node name, the editor doesn't work
4. Port 8091 already in use? `sudo ss -ltnp | grep 8091`
5. More than 12 people on one page? Ask some to leave

Turning collaborative editing off isn't a repair. People can lose text that they haven't published. Ask them to publish first.

Source: [editing problems](https://confluence.atlassian.com/doc/troubleshooting-collaborative-editing-858772087.html).

## Search Doesn't Find a Page

The page opens by its address, but search doesn't find it.

1. May the person see it? See [Access Control](../../security/access-control/index.md#why-can-or-cant-someone-see-it)
2. Was it changed just now? Wait some minutes. **Content Indexing** shows how many pages wait
3. Is the space archived?
4. One space only: rebuild the index of this **space**
5. Everything, or people can't be found: rebuild the whole [index](../../operations/procedures/index.md#rebuild-the-search-index)
6. If it comes back, look for a full disk, or a local home on NFS

## People Can't Sign In

| Who | Look at |
|---|---|
| One person | Is the account active, and in the right group? CAPTCHA? |
| All, with single sign-on | Certificate ended? Clock wrong? Service down? Use the [emergency way](../../security/authentication/index.md#emergency-access) |
| All, from the directory | **User Directories > Test**. Password of the service account ended? |
| *License limit* | **License Details**: how many people use it? Take *Can use* away from people who don't need it |

Test the directory from a node. `-W` asks for the password:

```bash
ldapsearch -H ldaps://<directory>:636 -D '<service_account_dn>' -W -b '<base_dn>' '(sAMAccountName=<user>)' cn memberOf
```

## Someone Can't Open a Page

Use **Inspect permissions**. Often a page **above** it has a view restriction. See [Access Control](../../security/access-control/index.md#how-the-rights-work-together).

## No Mail

1. **Mail Servers:** send a test mail
2. **Mail Queue:** do mails wait, or have an error?
3. `nc -zv <mail_server> 587` from each node
4. `logs/atlassian-confluence-outgoing-mail.log`

If thousands of old mails wait, think before you send them all.

## Attachments Don't Open

1. Is the shared home mounted on **this** node? `mount | grep <shared_home>`
2. Does the user of Confluence own the files?
3. File missing? Get it from the backup. Don't change the database

## The Disk Is Full

```bash
sudo du -xhd2 /var/atlassian/application-data/confluence | sort -h | tail -15
sudo du -xhd1 /opt/atlassian/confluence | sort -h | tail
```

- Safe to move away: old logs, old heap dumps, and old ZIP files in `backups/`. **First check that your real backup works**
- **Never delete** `attachments`, `index`, `journal`, `keys` or `secured`
- Many old versions of files? Set [retention rules](../../operations/procedures/index.md#old-versions-and-trash)
- Afterwards, restart the node and check the index. A full disk can damage it

## Verify

- The person who reported it says that it works
- No new errors in the log for 15 minutes
- [check-confluence.sh](../../operations/scripts/index.md#check-confluence) shows no problem

## See also

- [Diagnostics](../diagnostics/index.md)
- [Known Issues](../known-issues.md)
- [Escalation](../escalation/index.md)
