---
tags:
  - jira
  - security
  - hardening
search:
  boost: 1.5
description: "Make Jira Data Center safer: patches, closed cluster ports, admin access, allowlist, apps, rate limits, audit log and what to do after a break-in."
---
# Jira — Hardening

<div class="kb-summary">
The settings that protect Jira best, in order.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
a: "1 Patch"
b: "2 Close\nthe network"
c: "3 Few admins"
d: "4 Few apps"
e: "5 Watch"
a -> b
b -> c
c -> d
d -> e
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** system admin, and root on the nodes
- **Changes:** firewall and `setenv.sh` changes can stop Jira. Do one at a time
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

## 1. Patch

This matters more than everything below. Attackers look for old Jira servers.

- Use [a version with the December 2026 fixes](../../release-notes.md#security-fixes), and plan one update each month
- Subscribe to [Atlassian's alerts](https://www.atlassian.com/trust/security/advisories)
- Update the system, the proxy and the apps too

## 2. Close the Network

- If only your own people use Jira, put it **behind a VPN or an access proxy**, not on the open internet
- Only the proxy may reach port 8080
- Only the nodes may reach **40001 and 40011**. See [Ports](../../architecture/ports.md)
- From outside, block `/secure/admin` and `/plugins/servlet/upm` at the proxy

!!! danger "Firewall rules can lock you out"
    First allow SSH from your admin network, answers to open connections, and everything Jira needs. Keep a console open. Test a new SSH connection before you add the rule that blocks the rest.

## 3. Few Admins, and Safe Ones

- [2 to 4 system admins](../access-control/index.md#admins), with own accounts and a second factor
- Jira asks for the password again before admin work, and forgets it after 10 minutes. **Leave this on.** You can also limit admin work to certain IP addresses. See [Atlassian's guide](https://confluence.atlassian.com/adminjiraserver/configuring-secure-administrator-sessions-938847882.html)
- Jira runs as the user `jira`, **never as root**. This user may write only to `logs`, `temp` and `work` in the install folder, and to the home folders

## 4. Close Open Doors

| Setting | Value | Where |
|---|---|---|
| Mode | Private | System > General configuration |
| Sharing with anyone on the web | Off | System > General configuration |
| Allowlist | On, with few entries | System > Allowlist |
| Remote debugging, JMX over the network | Off | `setenv.sh` |
| Attachments | Limit the size | System > Attachments |

Never open **JMX** without a password and TLS. Someone could take over the server with it. An old page here did that.

## 5. Few Apps

An app can read everything in Jira. For each app, ask: who uses it, is it still updated, and does it send data out? Remove what nobody needs, in **Manage apps**. Try it on a test system first, because its fields and workflow steps go too.

## 6. Limit Scripts

**System > Rate limiting** protects Jira from scripts that ask too often. They get the answer `429`.

- It counts **per person and per node**
- First look at the access log to see what's normal. Then set a limit above it
- Add an exception for important systems

## 7. Watch

**System > Audit log > Settings:** set *Security* and *Permissions* to **Full**, if you have the space.

- Each node writes files to `<local_home>/log/audit`: up to 100 files of 100 MB
- Send them to your central log system **with TLS**. Someone who takes over the server can delete the local ones

Tell someone when you see:

- a new system admin, or a change to sign-in or directories
- a new or changed app
- an export of all data
- many failed sign-ins, or tokens used from new places

## After a Possible Break-In

1. Take Jira off the network. **Don't turn it off or build it again yet**: the traces would be lost
2. Call your security team. Save disks, memory and logs
3. Look for unknown admins, apps, tokens, webhooks and automation rules
4. Build it on **new** servers from a clean backup, with a fixed version
5. Replace all secrets: database, directory, mail, app links, tokens, sign-in and web certificates. Also the ones that people wrote in tickets

## Verify

From **outside** your network:

```bash
curl -s -o /dev/null -w '%{http_code}\n' https://jira.example.com/secure/admin/ViewApplicationProperties.jspa   # 403 or no answer
nc -zv -w 5 <jira_node> 40001        # must fail
nc -zv -w 5 <jira_node> 8080         # must fail
```

On a node:

```bash
ps -o user= -p "$(pgrep -u jira -o java)"                        # jira
grep -nE 'jmxremote|jdwp' <install>/bin/setenv.sh                # nothing
```

## See also

- [Access Control](../access-control/index.md)
- [Encryption](../encryption/index.md)
- [Release Notes](../../release-notes.md)
