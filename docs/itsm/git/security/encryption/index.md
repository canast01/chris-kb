---
tags:
  - git
  - security
description: "Sign commits and tags with an SSH key, check signatures, protect connections with TLS, and encrypt secrets and backups."
---
# Git — Encryption

<div class="kb-summary">
Sign your commits, check who made a tag, and protect connections and backups.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
a: "Your private key"
b: "Signed commit"
c: "List of trusted\npublic keys"
d: "Good signature\nor not"
a -> b: "signs"
b -> d
c -> d: "needed to check"
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** your own SSH key. For the server parts, admin
- **Changes:** signing changes only new commits. Old ones stay unsigned
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## Why Sign?

Anyone can write any name in a commit: `git config user.name` isn't checked. **Only a signature proves who made it.** Signing doesn't hide the content.

## Sign with Your SSH Key

```bash
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519.pub
git config --global commit.gpgsign true
git config --global tag.gpgsign true
```

Then add the same public key to your account **as a signing key**:

- GitHub: **Settings > SSH and GPG keys > New SSH key**, *Key type:* **Signing Key**. A key for sign-in alone isn't enough
- GitLab: usage type **Authentication & Signing**

The email address of the commit must belong to your account. Otherwise, the server says *Unverified*.

## Check Signatures

On your computer, Git needs a list of keys that you trust:

```bash
mkdir -p ~/.config/git
echo "colleague@example.com $(cat colleague.pub)" >> ~/.config/git/allowed_signers
git config --global gpg.ssh.allowedSignersFile ~/.config/git/allowed_signers
```

Check that the key is really from your colleague before you add it.

```bash
git verify-commit <commit>
git verify-tag <tag>
git log --format='%h %G? %an %s' -10
```

| Letter | Meaning |
|---|---|
| `G` | Good |
| `N` | No signature |
| `U` | Good, but you don't trust the key |
| `B` | **Bad.** Something changed |
| `E` | Git can't check it |

!!! warning "In a script, use `verify-commit` or `verify-tag`"
    `git log --show-signature` always ends with exit code 0, also for unsigned commits (tested). `git verify-commit` gave 1 for an unsigned commit, and also 1 without the list of trusted keys.

## What *Verified* on the Website Means

- GitHub keeps *Verified* on old commits, also after you delete the key
- By default, GitHub shows **nothing** on unsigned commits. *Vigilant mode* in your settings marks them as *Unverified*
- To allow only signed commits, turn on *Require signed commits* (GitHub ruleset) or *Reject unsigned commits* (GitLab push rule, Premium)
- A rebase or squash makes new commits. The old signatures are gone

## Connections

**Never switch off the certificate check** with `http.sslVerify`. Then anyone between you and the server can read your token. If your company has its own certificate authority:

```bash
git config --global http.https://gitlab.example.com/.sslCAInfo /etc/ssl/certs/<company_ca>.pem
```

On Windows, Git can use the Windows certificate store: `git config --global http.sslBackend schannel`.

### Certificate of the GitLab Server

```bash
sudo gitlab-ctl renew-le-certs                                     # Let's Encrypt
echo | openssl s_client -connect gitlab.example.com:443 -servername gitlab.example.com 2>/dev/null | openssl x509 -noout -enddate -issuer
```

For your own certificate: put `gitlab.example.com.crt` (with the whole chain) and `.key` in `/etc/gitlab/ssl/`, then run `sudo gitlab-ctl hup nginx`. Other certificate authorities that GitLab must trust go in `/etc/gitlab/trusted-certs/`.

## Data on Disk

Git doesn't encrypt a repository. Use disk encryption (LUKS, BitLocker, or your storage), on the server and on laptops.

Encrypt a backup before it leaves the building:

```bash
gpg --encrypt --recipient <backup_key> repo-<date>.bundle
```

Keep the private key in another place than the backup, and test that you can open the file.

## Secrets in a Repository

It's best not to have any: use a vault. If you must, encrypt them with [SOPS](https://github.com/getsops/sops). It encrypts only the values, so you can still see in a review which one changed.

**An encrypted secret stays in the history.** If the key gets out, all old versions are open. Then replace every secret.

## See also

- [Hardening](../hardening/index.md)
- [Authentication](../authentication/index.md)
- [Backup and Restore](../../operations/backup-restore/index.md)
