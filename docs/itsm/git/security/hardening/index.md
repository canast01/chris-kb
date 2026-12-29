---
tags:
  - git
  - security
description: "What to do when a password is in a repository, how to find secrets, and how to harden Git, GitLab and GitHub Enterprise Server."
---
# Git — Hardening

<div class="kb-summary">
What to do when a password is in Git, and how to make the server safer.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
a: "Secret found"
b: "1. Replace it now"
c: "2. Look who used it"
d: "3. Clean up"
a -> b
b -> c
c -> d
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** for a leaked secret, whoever can replace it. For server settings, admin
- **Changes:** cleaning the history changes all commit IDs, and stops the work of the whole team
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## A Secret Is in the Repository

**Someone may have copied it already.** On a public repository, programs find it within minutes. So do it in this order:

1. **Replace it now**, or turn it off. Don't clean up first
2. Look in the logs of the system: did someone use it?
3. Tell your security team
4. Remove it from the current files, and load it from a vault or a pipeline variable
5. Decide if you must clean the history. **If the secret no longer works, you usually don't have to**

### Clean the History

Only if the data can't be replaced, such as private data of people.

1. Tell everyone to push their work, and to stop
2. Make a [backup](../../operations/backup-restore/index.md)
3. In a **fresh clone**, with [git-filter-repo](https://github.com/newren/git-filter-repo) 2.47 or later:

    ```bash
    git filter-repo --sensitive-data-removal --invert-paths --path <file>
    ```

4. Look at the result, and push it as the tool tells you. You must allow force pushes for this moment
5. **Everyone deletes their clone, and clones again.** If one person merges an old copy, the secret is back
6. Hidden copies stay on the server:
    - GitHub: old pull requests and direct links still show it. Ask [GitHub Support](https://support.github.com/). They help only if you can't replace the secret
    - GitLab: see [remove data from a repository](https://docs.gitlab.com/user/project/repository/repository_size/)

All commit IDs change, and signatures are lost. Forks keep the old data.

## Look for Secrets

```bash
gitleaks git .          # the whole history
gitleaks dir .          # only the files here
gitleaks git --staged . # before a commit
```

Older guides use `gitleaks detect` and `gitleaks protect`. Those commands are out of date since version 8.19. A report can contain the secrets, so add `--redact` before you share it.

**Stop it before the push:**

- **GitHub:** push protection. It's free for public repositories. Private ones need GitHub Secret Protection
- **GitLab:** secret push protection, with Ultimate
- **Everyone:** run gitleaks in the pipeline. But then the secret is on the server already, so you must replace it

A check on each computer (*pre-commit*) helps, but anyone can skip it.

## On Your Computer

- Keep Git [up to date](../../release-notes.md#git). In 2026, a clone with submodules could run code
- Don't use `git clone --recurse-submodules` with a repository that you don't trust
- **Don't set `safe.directory` to `*`.** This warning protects you from the settings of another user. Fix the owner of the folder
- Look into `.git/hooks` and the scripts of a repository that you got as a zip file or on a USB stick, before you use it
- `git config --global transfer.fsckObjects true` makes Git check what it gets

## GitLab Server

| Setting | Where |
|---|---|
| Turn off sign-up, or ask for approval | **Admin > Settings > General > Sign-up restrictions** |
| Two-factor sign-in for everyone | **Admin > Settings > General > Sign-in restrictions** |
| Allow only Ed25519, and RSA from 4096 bits | **Admin > Settings > General > Visibility and access controls** |
| Private by default | The same page |
| No requests from webhooks to your internal network | **Admin > Settings > Network > Outbound requests** |
| Limit wrong sign-ins and requests | **Admin > Settings > Network** |

- Install [security updates](../../release-notes.md#gitlab) within days. After a fix is out, attackers can study it too
- Open only the [ports](../../architecture/ports.md) that you need
- **Don't run runners on the GitLab server.** A job can then reach your data
- Send `/var/log/gitlab/gitlab-rails/audit_json.log` to your log server

More: [GitLab hardening](https://docs.gitlab.com/security/hardening/).

## GitHub Enterprise Server

- Open port 8443 and 122 only for admins
- Turn on *private mode*, and TLS only
- Send the audit log to your log server
- Install patch versions within days, and don't stay on a version [without support](../../release-notes.md#github-enterprise-server)

## Check It Each Quarter

- [ ] gitleaks finds nothing new in the most important projects
- [ ] The version still gets security fixes
- [ ] The [access review](../access-control/index.md#review-access-every-three-months) is done
- [ ] A test push of a false secret is stopped, or the pipeline finds it
- [ ] Everybody knows the five steps at the top of this page

## See also

- [Access Control](../access-control/index.md)
- [Encryption and Signing](../encryption/index.md)
- [Diagnostics](../../troubleshooting/diagnostics/index.md)
