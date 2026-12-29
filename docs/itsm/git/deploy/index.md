---
tags:
  - deployment
  - git
search:
  boost: 1.5
description: "Set up Git on Linux, macOS or Windows: install, name and email, SSH key, first clone, safe settings and a test."
---
# Git — Environment Setup

<div class="kb-summary">
From nothing to a first clone, on your own computer.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
a: "1. Install"
b: "2. Name\nand email"
c: "3. SSH key"
d: "4. Clone"
e: "5. Settings"
a -> b
b -> c
c -> d
d -> e
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** an account on GitLab or GitHub, and the right to install software
- **Changes:** this page changes only your own computer
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## 1. Install

=== "RHEL, Fedora"
    ```bash
    sudo dnf install git
    ```
=== "Ubuntu, Debian"
    ```bash
    sudo apt update && sudo apt install git
    ```
=== "macOS"
    ```bash
    brew install git
    ```
=== "Windows"
    ```powershell
    winget install --id Git.Git -e
    ```

Then run `git --version`.

!!! warning "Old versions have a serious problem"
    In October 2026, Git fixed a problem that lets a bad repository **run code on your computer** when you clone it with its submodules (CVE-2026-111760). Fixed versions are 2.50.2, 2.51.3, 2.52.1, 2.53.1, 2.54.1, 2.55.1, 2.56.1 and later. Linux distributions often put the fix in an older version number, so check their security notice. On a Mac, `/usr/bin/git` comes from Apple, and has its own updates.

## 2. Your Name and Email

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

Every commit shows these, and everyone with the repository can see them. Use the same email address as in your GitLab or GitHub account. GitHub can give you a private address, if you don't want to show yours.

## 3. SSH Key

```bash
ssh-keygen -t ed25519 -C "you@example.com"
```

Give it a passphrase. Then show the **public** part, and add it to your account:

```bash
cat ~/.ssh/id_ed25519.pub
```

- GitHub: **Settings > SSH and GPG keys**
- GitLab: select your picture, **Edit profile**, then **Access > SSH keys**

Test it:

```bash
ssh -T git@github.com
```

The first time, SSH shows a fingerprint. **Compare it before you type `yes`.** For GitHub.com, the Ed25519 one must be `SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU`. All of them are [on this page](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints). For your own server, ask its admin.

GitHub then greets you, and says that it doesn't provide shell access. That's right. The exit code is 1, even though it worked.

## 4. Clone

```bash
git clone git@gitlab.example.com:<group>/<project>.git
cd <project>
git status
```

If the folder is there already, choose another name: `git clone <address> <new_folder>`.

No SSH allowed? Use the HTTPS address, with a token. See [Authentication](../security/authentication/index.md).

## 5. Useful Settings

```bash
git config --global init.defaultBranch main     # name of the first branch in a new repository
git config --global pull.ff only                # git pull never makes a merge by surprise
git config --global fetch.prune true            # forget branches that are gone on the server
git config --global rerere.enabled true         # remember how you solved a conflict
git config --global core.editor "code --wait"   # VS Code. Or: vim, nano
```

Without `init.defaultBranch`, Git 2.50 still calls the first branch `master` (tested). Git plans to change this to `main` in version 3.0.

On **Windows** only: `git config --global core.autocrlf true`. A `.gitattributes` file in the repository is better, because [it works for everyone](../architecture/design-standards/index.md#files-every-repository-needs).

## Files to Always Ignore

```bash
git config --global core.excludesFile ~/.gitignore_global
printf '%s\n' .DS_Store Thumbs.db '*.swp' .env >> ~/.gitignore_global
```

Keep this list short. Things like `build/` belong in the `.gitignore` of the project, so everyone has them.

## Verify

```bash
git config --global --list --show-origin
mkdir /tmp/git-test && cd /tmp/git-test && git init
echo test > README.md && git add README.md && git commit -m "Test"
git log --format='%an <%ae> %s'
```

The last line shows your name, your email address and `Test`.

## See also

- [Tasks](../operations/procedures/index.md)
- [Common Commands](../operations/cli-reference/index.md)
- [Common Issues](../troubleshooting/common-issues/index.md)
