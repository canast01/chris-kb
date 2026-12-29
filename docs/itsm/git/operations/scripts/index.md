---
tags:
  - git
  - operations
description: "Three tested scripts: back up repositories with a real test restore, check a GitLab server, and find work that exists only on one computer."
---
# Git — Operations Scripts

<div class="kb-summary">
Three tested scripts, for backup, a server check, and work that nobody else has.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
a: "backup-repos.sh"
b: "check-gitlab.sh"
c: "check-repo.sh"
x: "Exit code\n0 good, 1 problem, 2 not checked"
a -> x
b -> x
c -> x
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** read access to the repositories. For the server check, a computer on the monitoring allowlist
- **Changes:** the scripts never delete or change a repository. The first one writes new backup files
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

!!! warning "The old scripts are gone"
    This page had other scripts before. The webhook check called code 404 *OK*. The LFS report didn't work on macOS and some Linux systems. If you used them, use these or the tools below.

## Back Up Repositories

Makes one dated file for each repository. Then it **restores each file** to a temporary folder, checks it, and compares all branches and tags.

```bash
#!/usr/bin/env bash
# backup-repos.sh LIST_FILE BACKUP_FOLDER
# LIST_FILE has one repository per line: NAME ADDRESS
# Makes one dated bundle per repository, then restores it to a temporary folder to test it.
# Never deletes old backups. Git LFS files are NOT in a bundle.
# Exit: 0 = all saved and tested, 1 = at least one failed, 2 = wrong use
set -uo pipefail
umask 077
export GIT_TERMINAL_PROMPT=0   # fail instead of waiting for a password
[ $# -eq 2 ] && [ -r "$1" ] && [ -d "$2" ] || { echo "Usage: $0 LIST_FILE BACKUP_FOLDER" >&2; exit 2; }
list=$1; out=$(cd "$2" && pwd) || exit 2
stamp=$(date +%Y%m%d-%H%M%S); good=0; bad=0
work=$(mktemp -d) || exit 2
trap 'rm -rf "$work"' EXIT
refs() { git -C "$1" for-each-ref --format='%(refname) %(objectname)'; }

save() {
  local m="$work/$1.git" t="$work/$1.test" f="$out/$1-$stamp.bundle"
  git clone --quiet --mirror -- "$2" "$m" </dev/null      || { echo "can't copy it"; return 1; }
  [ -n "$(refs "$m")" ]                                  || { echo "it is empty"; return 1; }
  git -C "$m" bundle create --quiet "$f.part" --all      || { echo "can't make the bundle"; return 1; }
  git clone --quiet --mirror -- "$f.part" "$t" </dev/null || { echo "test restore failed"; return 1; }
  git -C "$t" fsck --full >/dev/null 2>&1                || { echo "damaged data in the backup"; return 1; }
  [ "$(refs "$m")" = "$(refs "$t")" ]                    || { echo "branches or tags are missing"; return 1; }
  mv "$f.part" "$f"
}

while read -r name url rest || [ -n "$name" ]; do
  case $name in ''|\#*) continue;; esac
  if [[ ! $name =~ ^[A-Za-z0-9_][A-Za-z0-9._-]*$ || -z $url || -n $rest ]]; then
    echo "FAILED  bad line in the list, near: $name"; bad=$((bad+1)); continue
  fi
  if why=$(save "$name" "$url" 2>"$work/err"); then
    echo "OK      $name"; good=$((good+1))
  else
    echo "FAILED  $name: $why"; sed 's#//[^/@]*@#//***@#g; s/^/        /' "$work/err" | tail -3; bad=$((bad+1))
    rm -f "$out/$name-$stamp.bundle.part"
  fi
  rm -rf "$work/$name.git" "$work/$name.test"
done < "$list"
echo "Saved and tested: $good   Failed: $bad"
[ "$bad" -eq 0 ] && [ "$good" -gt 0 ]
```

The list file:

```text
# name    address
website   git@gitlab.example.com:web/website.git
dns       git@gitlab.example.com:infra/dns.git
```

```bash
./backup-repos.sh repos.txt /backup/git
```

- It needs an SSH key with **read** access. Don't put a token in the list
- **Git LFS files, issues and merge requests aren't in it**
- It needs free space for two extra copies of the largest repository, in the temporary folder
- Copy the files to another place, and delete the old ones yourself

**Tested with:** a good repository, an empty one, a missing one, a damaged one, a bad line, a server that doesn't answer, and an empty list. Only the good one gave *OK*, and it left no half-finished files.

## Check a GitLab Server

```bash
#!/usr/bin/env bash
# check-gitlab.sh https://gitlab.example.com
# Asks GitLab if it and its services are ready. Read-only, no token.
# Your computer must be on the GitLab monitoring allowlist.
# Exit: 0 = all OK, 1 = a problem, 2 = could not check
set -uo pipefail
[ $# -eq 1 ] && [[ $1 == https://* ]] || { echo "Usage: $0 https://SERVER" >&2; exit 2; }
command -v jq >/dev/null || { echo "jq is not installed" >&2; exit 2; }
body=$(mktemp) || exit 2; trap 'rm -f "$body"' EXIT
code=$(curl -sS --max-time 20 -o "$body" -w '%{http_code}' "${1%/}/-/readiness?all=1") || { echo "PROBLEM: no answer"; exit 1; }
case $code in
  200|503) ;;
  404) echo "CAN'T CHECK: code 404. Is this computer on the monitoring allowlist?"; exit 2;;
  *)   echo "PROBLEM: code $code"; exit 1;;
esac
rows=$(jq -r 'to_entries[] | select(.value|type=="array") | .key as $k | .value[]
              | [$k, (.status // "none"), (.message // "")] | @tsv' "$body" 2>/dev/null) || rows=
[ -n "$rows" ] || { echo "CAN'T CHECK: the answer isn't the expected JSON"; exit 2; }
echo "$rows"
for need in db_check gitaly_check; do
  grep -q "^$need" <<<"$rows" || { echo "CAN'T CHECK: no result for $need"; exit 2; }
done
if [ "$code" = 200 ] && ! awk -F'\t' '$2!="ok"{f=1} END{exit !f}' <<<"$rows"; then
  echo "OK: all checks passed"
else
  echo "PROBLEM: see the lines that aren't ok"; exit 1
fi
```

```bash
./check-gitlab.sh https://gitlab.example.com
```

It ends with *OK* only if the answer contains the database **and** Gitaly. **Tested with made-up answers, not with a real GitLab:** all good, one Gitaly server down, codes 404, 500 and 503, a web page instead of data, and a certificate error.

## Find Work That Nobody Else Has

Run it before you delete a folder, or give a computer back.

```bash
#!/usr/bin/env bash
# check-repo.sh [FOLDER]
# Shows work that exists only on this computer, and checks for damage. Read-only: it doesn't fetch.
# Exit: 0 = nothing found, 1 = look at the lines marked with !, 2 = not a repository
set -uo pipefail
cd "${1:-.}" 2>/dev/null && git rev-parse --git-dir >/dev/null 2>&1 || { echo "Not a Git repository" >&2; exit 2; }
n=0; warn() { echo "! $*"; n=$((n+1)); }
if [ "$(git rev-parse --is-bare-repository)" = false ]; then
  c=$(git status --porcelain | wc -l | tr -d ' ');  [ "$c" = 0 ] || warn "$c changed or new files, not committed"
  git symbolic-ref -q HEAD >/dev/null || warn "Not on a branch (detached HEAD)"
  c=$(git stash list | wc -l | tr -d ' ');          [ "$c" = 0 ] || warn "$c stashes, only on this computer"
  if git rev-parse -q --verify HEAD >/dev/null; then
    c=$(git rev-list --count HEAD --branches --not --remotes)
    [ "$c" = 0 ] || warn "$c commits not on any server (as of the last fetch)"
  else warn "No commits yet"; fi
fi
git config --get-regexp '^remote\..*url$' | grep -qE '://([^/@ ]*:[^/@ ]+|(gh[a-z]_|github_pat_|glpat-)[^/@ ]+)@' && warn "A password or token is in a remote address"
git fsck --full --no-dangling >/dev/null 2>&1 || warn "Damage found. Run: git fsck --full. Don't repair before you make a copy"
[ "$n" = 0 ] && echo "OK: nothing found" || exit 1
```

```bash
for d in ~/projects/*/; do echo "== $d"; ./check-repo.sh "$d"; done
```

Run `git fetch` in the folder first, because the script uses what your computer knows. **Tested with:** a clean clone, changes, a stash, a commit that wasn't pushed, a password in the address, a damaged repository, and a new one.

It doesn't look at files that `.gitignore` hides. Show them with `git status --ignored`.

## Other Good Tools

| Tool | For |
|---|---|
| [gitleaks](https://github.com/gitleaks/gitleaks) | Finds passwords in files and history. See [Hardening](../../security/hardening/index.md#look-for-secrets) |
| [git-filter-repo](https://github.com/newren/git-filter-repo) | Removes a file from the whole history |
| [git-sizer](https://github.com/github/git-sizer) | Shows why a repository is large |

## See also

- [Backup and Restore](../backup-restore/index.md)
- [Health Checks](../health-checks/index.md)
- [Common Commands](../cli-reference/index.md)
