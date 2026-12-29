---
tags:
  - git
  - troubleshooting
search:
  boost: 1.5
description: "When and how to call for help with GitLab or GitHub: status pages, support portals, what to send, and what not to change first."
---
# Git — Escalation

<div class="kb-summary">
When to call for help, who to call, and what to send.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
a: "Status page"
b: "Save the facts"
c: "Your Git admin"
d: "GitLab or GitHub\nsupport"
a -> b
b -> c
c -> d
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** for a support ticket, a paid plan, and a person who is registered as a contact
- **Changes:** a support file can have names, addresses and server details in it. Look at it before you send it
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## Is It a Known Outage?

- GitHub: [githubstatus.com](https://www.githubstatus.com/)
- GitLab.com: [status.gitlab.com](https://status.gitlab.com/)

If it's there, wait and tell your team. Everybody can still commit: only the push must wait.

## How Urgent?

These levels are our proposal. The contract of your support has its own.

| Level | Example | Do |
|---|---|---|
| **1** | Nobody can work, or **data is lost** | Call at once, day or night |
| **2** | Pushes or pipelines fail for many | Within one hour |
| **3** | One project, or a slow server | The same day |
| **4** | A question | Ticket |

**A leaked secret isn't a support case.** [Replace it first](../../security/hardening/index.md#a-secret-is-in-the-repository), and call your security team.

## Before You Call, Don't

- Don't run `git gc`, `prune` or `repack` on a damaged repository
- Don't install an older version over a new one
- Don't delete logs to make space. Move them to another disk
- Don't restore over the server before you save its present state

## Save the Facts First

```bash
date -u
git --version
git ls-remote <address> HEAD
```

Write down: the exact message, the time **with time zone**, who and what is affected, what changed last, the version of the server, and the `correlation_id` or `X-Request-Id`.

## GitLab Support

Portal: [support.gitlab.com](https://support.gitlab.com/). You need Premium or Ultimate. With the Free version, ask in the [GitLab forum](https://forum.gitlab.com/).

```bash
sudo gitlab-rake gitlab:env:info
sudo gitlabsos
```

`gitlabsos` collects logs and the state of the server in one file. GitLab has it built in since 18.3. For older versions, get it from the [GitLab project](https://gitlab.com/gitlab-com/support/toolbox/gitlabsos).

Never send `gitlab-secrets.json`.

## GitHub Support

Portal: [support.github.com](https://support.github.com/).

```bash
ssh -p 122 admin@<server> -- 'ghe-support-bundle -o' > support-bundle.tgz
```

It has the logs of the last two days. For a cluster, use `ghe-cluster-support-bundle`. GitHub removes known tokens and keys from these logs, but look at your own scripts and hooks.

## Text for a Ticket

```text
Problem:   Push fails with "<message>" for all users of <group>
Since:     2026-12-20 14:05 UTC
Affected:  About 40 people, 12 projects. Clone still works
Version:   GitLab 19.6.4 EE, one server, Ubuntu 24.04
Changed:   Update from 19.5.11 on 2026-12-20 at 13:00 UTC
Tried:     gitlab-ctl status: all run. Disk 61% full
Request:   <correlation_id>
Attached:  gitlabsos file
```

## After It's Solved

Write down the reason, the fix, and how you would see it earlier. Add it to [Common Issues](../common-issues/index.md) if it can come back.

## See also

- [Diagnostics](../diagnostics/index.md)
- [Backup and Restore](../../operations/backup-restore/index.md)
