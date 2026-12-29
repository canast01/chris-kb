---
tags:
  - github-actions
  - operations
description: "Back up a GitHub repository and its Actions settings, keep secrets safe elsewhere, and restore to a new repository without starting deployments."
---
# GitHub Actions — Backup & Restore

<div class="kb-summary">
Your workflows are in Git. The secrets, environments and rules aren't. This page shows how to save both.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
g: "Git: code\nand workflows"
s: "Settings: rules,\nenvironments"
p: "Secrets"
b: "Backup"
v: "Password vault"
g -> b: "git bundle"
s -> b: "script"
p -> v: "by hand"
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- **Access:** read access for the code. Admin for the settings
- **Changes:** a backup only reads. A restore writes to a repository
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

## What You Must Save

| What | Where it is | How to save it |
|---|---|---|
| Workflows and code | Git | A copy of the repository |
| Rules, environments, variables | Settings | [The script below](#save-the-settings) |
| **Values of secrets** | GitHub never shows them again | A password vault, **when you create them** |
| Logs and artifacts | Deleted after 90 days | Download the ones that you must keep |
| Your own runners | On your machine | Notes or code that can build a new one. Don't save the registration |
| Issues, pull requests, releases | GitHub | Not part of this backup. See [GitHub's page](https://docs.github.com/en/repositories/archiving-a-github-repository/backing-up-a-repository) |

## Save the Code

```bash
git clone --mirror https://github.com/OWNER/REPO.git
git -C REPO.git bundle create "../REPO-$(date +%F).bundle" --all
git -C REPO.git bundle verify "../REPO-$(date +%F).bundle"
```

A *bundle* is one file with all branches, tags and the history. Save it **with another provider**, and keep several days.

!!! warning "A mirror alone isn't a backup"
    If someone deletes a branch, the next update of a mirror can delete it there too. The dated bundles keep it. Files in Git LFS aren't inside a bundle: also run `git lfs fetch --all`, and save the folder.

## Save the Settings

This script saves the settings as files. It saves only the **names** of the secrets.

```bash title="save-settings.sh"
#!/usr/bin/env bash
# Saves the Actions settings of a repository as files. Only reads from GitHub.
# It saves the NAMES of secrets. GitHub never gives out the values.
# Usage: save-settings.sh OWNER/REPO FOLDER
set -euo pipefail
repo=${1:?Usage: save-settings.sh OWNER/REPO FOLDER}
out=${2:?Usage: save-settings.sh OWNER/REPO FOLDER}/$(date -u +%Y-%m-%dT%H%M%SZ)
umask 077
mkdir -p "$out"
failed=0

save() {
  if gh api "$2" > "$out/$1.json" 2> "$out/$1.err"; then
    rm "$out/$1.err"
    echo "saved   $1"
  else
    echo "FAILED  $1: $(head -1 "$out/$1.err")"
    failed=1
  fi
}

save actions         "repos/$repo/actions/permissions"
save token           "repos/$repo/actions/permissions/workflow"
save secret-names    "repos/$repo/actions/secrets?per_page=100"
save variables       "repos/$repo/actions/variables?per_page=30"
save environments    "repos/$repo/environments?per_page=100"
save rulesets        "repos/$repo/rulesets?per_page=100"
save runners         "repos/$repo/actions/runners?per_page=100"

for id in $(jq -r '.[].id' "$out/rulesets.json" 2>/dev/null); do
  save "ruleset-$id" "repos/$repo/rulesets/$id"
done
echo "Folder: $out"
exit "$failed"
```

```bash
bash save-settings.sh OWNER/REPO <backup-folder>
```

The files show how you protect your repository, so keep them private. Lists with more than 100 secrets or environments, or 30 variables, are cut off.

## Restore a Deleted File or Workflow

You don't need a backup for this. It's in the history:

```bash
git log --oneline --all -- .github/workflows/<file.yml>
git restore --source <commit> .github/workflows/<file.yml>
git status --short
```

Use the last commit in which the file was still good. Then commit it on a branch, and open a pull request.

## Restore a Deleted Repository

**First ask GitHub to bring it back.** An owner can restore many deleted repositories for **90 days**, in the settings of the account or organization, under **Deleted repositories**. See [GitHub's page](https://docs.github.com/en/repositories/creating-and-managing-repositories/restoring-a-deleted-repository).

If that isn't possible, build a new one:

1. Create a **new, empty, private** repository.
2. **Turn Actions off** before you push: **Settings > Actions > General > Disable actions**. If not, the push can start your deployments.
3. Push the branches and tags from the bundle:

```bash
git clone --mirror REPO-<date>.bundle restore.git
git -C restore.git push https://github.com/OWNER/<new-repo>.git 'refs/heads/*:refs/heads/*' 'refs/tags/*:refs/tags/*'
```

4. Set the rules, environments and variables again. Use the saved files as a list.
5. Set the secrets from your vault, one by one, with `gh secret set <SECRET_NAME>`.
6. Set up your runners again.
7. Check the trust rules in AWS, Azure or Vault. **A new repository has another OIDC subject**, so the old rule doesn't fit any more.
8. Turn Actions on, and start a workflow that only tests.

## Verify

- [ ] `git bundle verify` says that the file is okay
- [ ] You restored it to a test repository, at least twice a year
- [ ] Each name in the saved `secret-names.json` has a value in your vault

## See also

- [Change a secret](../procedures/index.md#change-a-secret)
- [Git](../../../../itsm/git/index.md)
