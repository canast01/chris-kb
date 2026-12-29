---
tags:
  - troubleshooting
  - git
  - gitlab
  - github
  - itsm
  - known-issues
description: "Known problems and error messages in Git, GitLab and GitHub, with the reason, the fix and the source for each."
---
# Git / GitLab / GitHub — Known Issues and Error Codes

<div class="kb-summary">
Error messages and known problems, with the reason and the fix.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
m: "Message"
t: "Find it in a table"
f: "Fix"
e: "Not here?\nDiagnostics"
m -> t
t -> f
t -> e
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** your clone. For server fixes, admin
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## Security Problems in Git

| Problem | Affected | Fix |
|---|---|---|
| CVE-2026-111760: a clone with submodules can run code | Git before the October 2026 fixes | [Update](../release-notes.md#git) to 2.50.2, 2.51.3, 2.52.1, 2.53.1, 2.54.1, 2.55.1, 2.56.1 or later |

## Connections

| Message | Reason | Fix |
|---|---|---|
| `kex_exchange_identification: Connection closed by remote host` | The SSH server has too many new connections at once (`MaxStartups`), or a firewall closes them | Look for `maxstartups` in the SSH log of the server. GitLab suggests `MaxStartups 100:30:200` in `/etc/ssh/sshd_config`. Test it with `sudo sshd -t` before the restart |
| `curl 92 HTTP/2 stream 0 was not closed cleanly` | Slow or bad connection, or a proxy | Try SSH. Or, for this repository: `git config http.version HTTP/1.1` |
| `Broken pipe` during a push | The connection was quiet for too long | Add `ServerAliveInterval 60` to `~/.ssh/config` |
| `RPC failed; HTTP 413` | A proxy before the server limits the size | Raise the limit there, or push over SSH |
| `HTTP Basic: Access denied` (GitLab) | Two-factor sign-in is on, and you used your password. Or the token ended | Use a [token or SSH](../security/authentication/index.md#which-one-to-use) |

Source: [GitLab, Git troubleshooting](https://docs.gitlab.com/topics/git/troubleshooting_git/).

## GitHub Codes

| Code | Meaning | Fix |
|---|---|---|
| `GH001` | A file is above 100 MiB | [Take it out of the commit](common-issues/index.md#the-server-refuses-the-push), or use Git LFS |
| `GH006` | Branch protection stops the push | Use a branch and a pull request |
| `GH013` | A ruleset or the secret check stops the push | Read the next lines of the message. They name the rule |

## GitLab Server

| Problem | Reason | Fix |
|---|---|---|
| Error 502 after a restart | Puma needs some minutes | Wait. Then [look at the logs](diagnostics/index.md#gitlab-server) |
| The upgrade stops, and names *batched background migrations* | The last upgrade wasn't finished | [Wait for them](../operations/install-upgrade/index.md#gitlab-each-stop) in the old version |
| Error 500 on settings or CI/CD variables after a restore | `gitlab-secrets.json` is missing or wrong | Put the right file back, then `sudo gitlab-ctl reconfigure` and restart |
| `/-/readiness` gives 404 | Your computer isn't on the monitoring allowlist | [Add it](../operations/health-checks/index.md#what-the-gitlab-addresses-really-test) |
| `/-/health` is good, but nothing works | This address doesn't test the database | Use `/-/readiness?all=1` |
| A path like `group/project.git` doesn't exist on the disk | GitLab uses hashed names | Look at **Admin > Projects**, *Relative path* |
| Many SAML users can't sign in since today | The certificate of the sign-in service changed | Put in the new fingerprint |

## Behavior That Looks Like a Bug

All of these are normal (tested with Git 2.50.1):

| You see | Reason |
|---|---|
| `git bundle verify` says *okay* for a damaged file | It reads only the list at the start. [Test with a clone](../operations/backup-restore/index.md) |
| `--force-with-lease` still overwrites a colleague | Something fetched in the background. Add `--force-if-includes` |
| *Already up to date*, but the work is missing | The merge was reverted before |
| `git branch -d` refuses a branch that is merged | It was merged with *squash* |
| `git push --all --tags` fails | You can't use the two together |
| `git log --show-signature` ends with 0 for unsigned commits | Use `git verify-commit` in scripts |

## See also

- [Git — Common Issues](common-issues/index.md)
- [Jira — Known Issues](../../jira/troubleshooting/known-issues.md)
- [Ansible — Known Issues](../../../automation/ansible/troubleshooting/known-issues.md)
