---
tags:
  - confluence
  - security
  - hardening
search:
  boost: 1.5
description: "Make Confluence Data Center safer: patches, closed ports, few administrators, the allowlist, apps, rate limits, audit log and break-in steps."
---
# Confluence — Hardening

<div class="kb-summary">
The settings that protect Confluence best, in order.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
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
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** system administrator, and root on the nodes
- **Changes:** firewall and `setenv.sh` changes can stop Confluence. Do one at a time
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

## 1. Patch

This matters more than everything below. Attackers have often broken into old Confluence servers.

- Use [a version with the December 2026 fixes](../../release-notes.md#security-fixes), and plan one update each month
- Subscribe to [Atlassian's alerts](https://www.atlassian.com/trust/security/advisories)
- Update the system, the proxy and the apps too

## 2. Close the Network

- If only your own people use Confluence, put it **behind a VPN or an access proxy**, not on the open internet
- Only the proxy may reach port 8090
- Only the nodes may reach **5801, 5701, 25500 and 54327**. See [Ports](../../architecture/ports.md)
- From outside, block `/admin` and `/plugins/servlet/upm` at the proxy

!!! danger "Firewall rules can lock you out"
    First allow SSH from your admin network, answers to open connections, and everything Confluence needs. Keep a console open. Test a new SSH connection before you add the rule that blocks the rest.

## 3. Few Administrators, and Safe Ones

- As few as possible in `confluence-administrators`. See [Access Control](../access-control/index.md#administrators)
- Confluence asks for the password again before admin work, and forgets it after 10 minutes without work. **Leave this on**
- Use a second factor. See [Authentication](../authentication/index.md)
- Confluence runs as its own user, **never as root**. Only this user can read the home folders

## 4. Close Open Doors

| Setting | Value | Where |
|---|---|---|
| Remote API (XML-RPC and SOAP), 9.x and older | **Off** | Further Configuration |
| Anonymous access | Off, if nobody needs it | Global permissions |
| People can create their own account | Off | User management > User signup options |
| Allowlist | On, with few entries | Allowlist |
| HTML macros and custom HTML | Off | Manage apps. Locked by default from 11.0 |
| Remote debugging, JMX over the network | Off | `setenv.sh` |
| Attachments | Limit the size | Further Configuration |

An HTML macro lets anyone who can write a page run scripts in the browsers of all readers.

## 5. Few Apps

An app can read everything in Confluence. For each app, ask: who uses it, is it still updated, and does it send data out? Remove what nobody needs. Try it on a test system first, because its macros go too.

## Rate Limits

**General Configuration > Rate limiting** protects Confluence from scripts that ask too often. They get the answer `429`. From 11.0, it's on by default.

- It counts **per person**, and only for the API, not for work in the browser
- First look at the access log to see what's normal. Then set a limit above it
- Add an exception for important systems

Source: [rate limiting](https://confluence.atlassian.com/doc/improving-instance-stability-with-rate-limiting-992679004.html).

## Audit Log

**General Configuration > Audit log > Settings.**

| Setting | Advice |
|---|---|
| Coverage | At least *Base*. For security and permissions: **Full**, if you have the space |
| How long | A new site keeps events for 3 years. The database holds at most 10 million |
| Export | At most the newest 100,000 events |

- Each node also writes files to `<local_home>/log/audit`
- Send them to your central log system **with TLS**. Someone who takes over the server can delete the local ones

Source: [auditing](https://confluence.atlassian.com/doc/auditing-in-confluence-829076528.html).

## Watch

- **Security alerts:** `https://confluence.example.com/plugins/servlet/lighthouse`. The people in the group `security-monitoring-alerts` get a mail. If this group has members, **only** they get it, so keep it up to date
- Tell someone when you see: a new administrator, a change to sign-in or directories, a new app, an export of a whole space, or many failed sign-ins

## After a Possible Break-In

1. Take Confluence off the network. **Don't turn it off or build it again yet**: the traces would be lost
2. Call your security team. Save disks, memory and logs
3. Look for unknown administrators, apps, tokens and webhooks
4. Build it on **new** servers from a clean backup, with a fixed version
5. Replace all secrets: database, directory, mail, application links, tokens and certificates. Also passwords that people wrote on **pages**

## Verify

From **outside** your network:

```bash
curl -s -o /dev/null -w '%{http_code}\n' https://confluence.example.com/admin/console.action   # 403 or no answer
nc -zv -w 5 <confluence_node> 5801        # must fail
nc -zv -w 5 <confluence_node> 8090        # must fail
```

On a node:

```bash
ps -eo user,args | grep '[c]atalina'                             # not root
grep -nE 'jmxremote|jdwp' <install>/bin/setenv.sh                # nothing
```

Source for this page: [Atlassian's best practices](https://confluence.atlassian.com/doc/best-practices-for-configuring-confluence-security-216433533.html).

## See also

- [Access Control](../access-control/index.md)
- [Encryption](../encryption/index.md)
- [Release Notes](../../release-notes.md)
