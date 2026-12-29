---
tags:
  - git
  - troubleshooting
search:
  boost: 1.5
description: "Find out why Git is slow or fails: trace commands, GitLab logs and checks, damaged repositories, and GitHub Enterprise Server tools."
---
# Git — Diagnostics

<div class="kb-summary">
How to find the reason: your computer, the network, or the server.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: down
q: "Who has the problem?" {shape: diamond}
a: "Only you\nyour computer"
b: "One repository\nsize or damage"
c: "Everyone\nserver or network"
q -> a
q -> b
q -> c
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** your clone. For the server, admin
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## Start Here

1. Does it fail for one person, one repository, or everyone?
2. When did it work last? What changed: password, network, update?
3. Does `git ls-remote <address> HEAD` work? Then sign-in and network are fine
4. Is there a [known outage](../escalation/index.md#is-it-a-known-outage)?

## On Your Computer

```bash
git --version
git config --list --show-origin
git remote -v
ssh -vT git@<server>
```

| To see | Command |
|---|---|
| What Git does | `GIT_TRACE=1 git <command>` |
| Which step is slow | `GIT_TRACE2_PERF=1 git <command>` |
| Problems with HTTPS | `GIT_TRACE_CURL=1 git <command>` |
| Problems with SSH | `GIT_SSH_COMMAND="ssh -vvv" git <command>` |
| What Git and the server say | `GIT_TRACE_PACKET=1 git <command>` |

!!! warning "Read a trace before you send it"
    `GIT_TRACE_CURL` hides the sign-in header by default. But GitLab warns that such traces may contain passwords, and an address with a token in it shows too.

## A Slow Repository

```bash
git count-objects -vH
git rev-list --objects --all |
  git cat-file --batch-check='%(objecttype) %(objectsize) %(rest)' |
  awk '$1=="blob"' | sort -k2 -nr | head -20
```

`size-pack` is the real size. The second command shows the 20 largest files in the whole history, in bytes. For a clean-up, run `git maintenance run`. It's safe, but wait with it if you still want to [recover something](../../operations/procedures/index.md#recover-lost-work).

## Damaged Repository

`git fsck --full` says `missing`, `broken link` or `corrupt`.

!!! danger "Copy first. Don't repair the only copy"
    Copy the whole folder, with `.git`. Don't run `git gc`, `git prune` or `git repack -d`: they can delete parts that you still need.

**On your computer:**

1. Is your work on the server? Clone again into a **new** folder, and copy your changed files into it
2. Commits that aren't pushed: in the old folder, try `git push origin <branch>`, or `git format-patch origin/main`
3. A missing object may exist in another clone: `git cat-file -e <object_id>` there ends with 0 if it has it

**Check the disk too.** Damage often comes from a bad disk, a full disk, or a crash. A `.git` folder in OneDrive, Dropbox or on a network share is another usual reason.

**On a GitLab server:** stop writing to this project, and don't copy files into the folder by hand. **Restore from a backup, or push from a good clone to a new project.** If neither works, [call support](../escalation/index.md).

## GitLab Server

```bash
sudo gitlab-ctl status
sudo gitlab-rake gitlab:check SANITIZE=true
sudo gitlab-ctl tail gitaly
df -h; df -i; free -h
```

| Problem | Log in `/var/log/gitlab/` |
|---|---|
| Error page 500 | `gitlab-rails/production_json.log` |
| API | `gitlab-rails/api_json.log` |
| Git over SSH | `gitlab-shell/gitlab-shell.log` |
| Repository on disk | `gitaly/current` |
| Webhooks and email | `sidekiq/current` |
| Jira and other tools | `gitlab-rails/integrations_json.log` |
| Repository check | `gitlab-rails/repocheck.log` |
| Error 502 | `nginx/gitlab_error.log`, `puma/current` |

**Follow one request:** each answer has an `X-Request-Id`. GitLab calls it `correlation_id`, and all logs have it:

```bash
curl -sSI https://gitlab.example.com/<group>/<project> | grep -i x-request-id
sudo grep -rh '<request_id>' /var/log/gitlab/ | head
```

**Slow requests:**

```bash
sudo tail -5000 /var/log/gitlab/gitlab-rails/production_json.log |
  jq -r 'select(.duration_s > 5) | [.time, .duration_s, .path] | @tsv'
```

After a start, error 502 for some minutes is normal. If it stays, look at the memory: `dmesg -T | grep -i 'out of memory'`.

## GitHub Enterprise Server

```bash
ssh -p 122 admin@<server> -- ghe-version
ssh -p 122 admin@<server> -- ghe-check-disk-usage
ssh -p 122 admin@<server> -- ghe-diagnostics > diagnostics.txt
ssh -p 122 admin@<server> -- ghe-repl-status -v
```

Look also at **Monitor** in the Management Console, on port 8443.

## See also

- [Common Issues](../common-issues/index.md)
- [Escalation](../escalation/index.md)
- [Health Checks](../../operations/health-checks/index.md)
