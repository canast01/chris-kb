---
tags:
  - git
  - security
description: "Sign in to GitLab and GitHub with SSH keys or tokens, store passwords safely, use short-lived job tokens, and enforce two-factor sign-in."
---
# Git — Authentication

<div class="kb-summary">
Which sign-in to use for people, pipelines and scripts, and how to keep it safe.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: down
q: "Who signs in?" {shape: diamond}
a: "A person\nSSH key"
b: "A pipeline\nthe job's own token"
c: "A script\ndeploy key or project token"
q -> a
q -> b
q -> c
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** your own account. For server rules, admin
- **Changes:** a wrong change to sign-in can lock people out. Keep one session open while you test
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## Which One to Use

| Who | Use | Why |
|---|---|---|
| A person | SSH key with a passphrase | Nothing secret goes to the server |
| A person without SSH access | Token, saved by a credential helper | Git over HTTPS doesn't take a normal password when two-factor sign-in is on |
| A GitLab pipeline | `CI_JOB_TOKEN` | It works only while the job runs |
| GitHub Actions | `GITHUB_TOKEN` | The same |
| A server that reads one repository | Read-only deploy key | It opens nothing else |
| A script that uses the API | Project or group token, with an end date | It doesn't belong to a person who may leave |

**Never use a person's token for a shared script.** It can do everything that person can do.

## SSH Keys

```bash
ssh-keygen -t ed25519 -C "<name>@<computer>"
```

- One key for each computer. If you lose the computer, you delete only that key
- Always set a passphrase. `ssh-add` remembers it for the session. On a Mac: `ssh-add --apple-use-keychain ~/.ssh/id_ed25519`
- Need RSA for an old system? Use at least 4096 bits: `ssh-keygen -t rsa -b 4096`
- For more safety, use a key on a USB security key: `ssh-keygen -t ed25519-sk`

### Two Accounts on One Computer

```text
# ~/.ssh/config
Host github-work
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_work
    IdentitiesOnly yes
```

Then clone with `git clone git@github-work:<organization>/<repository>.git`. Without `IdentitiesOnly yes`, SSH may offer the wrong key first.

### The First Connection

SSH shows a fingerprint. Compare it with the official one **before** you type `yes`. [GitHub](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints) publishes its own. For your GitLab, the admin can show it:

```bash
sudo ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

!!! warning "`ssh-keyscan` doesn't check anything"
    It saves whatever key answers, even one from an attacker. If a script needs it, compare the fingerprint first: `ssh-keyscan -t ed25519 <server> | ssh-keygen -lf -`.

## Tokens

| Platform | Good to know |
|---|---|
| **GitLab** | An end date is normal: at most 365 days by default. Tokens end at **midnight UTC** |
| **GitHub** | Use *fine-grained* tokens: you choose the repositories and the rights. GitHub deletes tokens that nobody used for a year |

Give each token the smallest rights, an end date, and a name that says what uses it. Put the end date in your calendar.

**Don't put a token in an address** like `https://user:token@…`. It stays in `.git/config`, and `git remote -v` shows it. Look for it with:

```bash
git config --get-regexp '^remote\..*url$'
```

If you find one, **replace the token**, then clean the address: `git remote set-url origin <address_without_token>`.

## Save a Password or Token

| Computer | Command |
|---|---|
| Windows | `git config --global credential.helper manager` (Git for Windows has it) |
| macOS | `git config --global credential.helper osxkeychain` |
| Linux with a desktop | Git Credential Manager, or `libsecret` |
| Linux without one | `git config --global credential.helper 'cache --timeout=3600'` |

**Don't use `store`.** It writes the password into `~/.git-credentials` as plain text.

## Two-Factor Sign-In

- **GitLab:** **Admin > Settings > General > Sign-in restrictions**. Give people some days to set it up
- **GitHub:** **Settings > Authentication security** in the organization. Look first who doesn't have it

Everyone should save the recovery codes in a password manager. With two-factor sign-in, Git over HTTPS needs a token. SSH works as before.

## LDAP and SAML

See [Integrations](../../architecture/integrations/index.md#ldap-for-gitlab). If someone leaves, turn off the account in your directory **and** check for SSH keys, tokens and deploy keys that they made.

## Verify

```bash
ssh -T git@gitlab.example.com                 # greets you by name
ssh -vT git@gitlab.example.com 2>&1 | grep -E 'Offering|Accepted|accepts'
git ls-remote <address> HEAD                  # works without a clone
```

## See also

- [Access Control](../access-control/index.md)
- [Hardening](../hardening/index.md)
- [Environment Setup](../../deploy/index.md)
