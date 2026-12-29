---
tags:
  - github-actions
  - operations
description: "Three tested read-only scripts for GitHub Actions: failed and waiting runs, runner versions, and actions that are not fixed to a commit."
---
# GitHub Actions — Scripts

<div class="kb-summary">
Three small scripts that only read. Each one ends with an error if it finds a problem, so you can use it in a job.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
a: "runs-report\nfailed or waiting"
b: "runner-check\noffline or old"
c: "find-unpinned\nversions that move"
r: "Exit 0: good\nExit 1: look at it"
a -> r
b -> r
c -> r
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

!!! danger "An older script on this page wrote a Vault token to `/tmp`"
    It was removed. **Did you use it?** Then other users of that machine could read the token. Tell your security team, and let them decide what to do first. Keep the logs. Then replace the Vault token, the AppRole secret ID, and the secrets that the script copied. For new work, let the workflow [get its secrets from Vault](../../architecture/integrations/index.md#hashicorp-vault) with a short token.

## Before you begin

- **Access:** read access to the repository. `runner-check.sh` needs admin
- **Changes:** none. The scripts only read
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

- **Tools:** `bash`, `jq`, and [`gh`](../cli-reference/index.md#install-it), signed in

## Failed and Waiting Runs

```bash title="runs-report.sh"
#!/usr/bin/env bash
# Shows failed runs and runs that wait too long. Only reads.
# Usage: runs-report.sh OWNER/REPO [hours] [minutes]
set -euo pipefail
repo=${1:?Usage: runs-report.sh OWNER/REPO [hours] [minutes]}
hours=${2:-24}
wait_min=${3:-30}
fields=databaseId,workflowName,headBranch,createdAt,url

since=$(jq -nr --argjson h "$hours" 'now - $h*3600 | todate')
failed=$(gh run list -R "$repo" --status failure --created ">=$since" --limit 200 --json "$fields")
echo "Failed in the last $hours hours: $(jq length <<<"$failed")"
jq -r '.[] | "  \(.createdAt)  \(.workflowName)  \(.headBranch)  \(.url)"' <<<"$failed"

queued=$(gh run list -R "$repo" --status queued --limit 200 --json "$fields")
old=$(jq --argjson m "$wait_min" '[.[] | select((.createdAt | fromdate) < now - $m*60)]' <<<"$queued")
echo "Waiting longer than $wait_min minutes: $(jq length <<<"$old")"
jq -r '.[] | "  \(.createdAt)  \(.workflowName)  \(.headBranch)  \(.url)"' <<<"$old"

[ "$(jq length <<<"$failed")" -eq 0 ] && [ "$(jq length <<<"$old")" -eq 0 ]
```

This looks at the last 24 hours, and at runs that wait for more than 30 minutes:

```bash
bash runs-report.sh OWNER/REPO 24 30
```

It shows 200 runs at most.

## Runners That Are Offline or Old

```bash title="runner-check.sh"
#!/usr/bin/env bash
# Shows each self-hosted runner, and when GitHub stops giving it jobs. Only reads.
# Usage: runner-check.sh repos/OWNER/REPO   or   runner-check.sh orgs/ORG
set -euo pipefail
scope=${1:?Usage: runner-check.sh repos/OWNER/REPO or orgs/ORG}
runners=$(gh api --paginate "$scope/actions/runners?per_page=100" --jq '.runners[]' | jq -s .)
echo "Runners: $(jq length <<<"$runners")"
bad=0
while IFS=$'\t' read -r name status busy version; do
  [ -n "$name" ] || continue
  end=unknown
  if [ "$version" != "-" ]; then
    end=$(gh api "$scope/actions/runners/deprecations/$version" --jq '.runtime_deprecates_at // "no date yet"')
  fi
  echo "$name  status=$status  busy=$busy  version=$version  jobs stop: $end"
  if [ "$status" != "online" ]; then bad=1; fi
  if [[ "$end" == 20* ]]; then bad=1; fi
done < <(jq -r '.[] | [.name, .status, .busy, (.version // "-")] | @tsv' <<<"$runners")
exit "$bad"
```

```bash
bash runner-check.sh repos/OWNER/REPO
bash runner-check.sh orgs/<org>
```

`jobs stop` is the day when GitHub gives this version no more jobs. If you see a date, plan the update. We tested this script with made-up runners, because our repository has none.

## Find Actions That Aren't Fixed

```bash title="find-unpinned.sh"
#!/usr/bin/env bash
# Lists actions that aren't fixed to a full commit SHA. Only reads.
# Usage: find-unpinned.sh [folder of a repository]
set -euo pipefail
cd "${1:-.}/.github"
if [ -f workflows/actions.lock ]; then
  echo "There is a lockfile. Check it with: gh actions-lock --verify"
fi
list=$(grep -rnE --include='*.yml' --include='*.yaml' '^[[:space:]]*(-[[:space:]]+)?uses:' . \
  | grep -vE 'uses:[[:space:]]*["'\'']?(\./|\$/)' \
  | grep -vE '@[0-9a-f]{40}|@sha256:[0-9a-f]{64}' || true)
if [ -z "$list" ]; then
  echo "All actions are fixed to a commit."
else
  echo "$list"
  exit 1
fi
```

```bash
bash find-unpinned.sh <folder-of-the-repository>
```

If you use a [lockfile](../../architecture/design-standards/index.md#fixed-versions), short versions in the list are fine. Then the command `gh actions-lock --verify` is the right check.

## Run One Each Morning

```yaml
name: Morning check
on:
  schedule:
    - cron: '23 6 * * *'
  workflow_dispatch:
permissions:
  contents: read
  actions: read
jobs:
  report:
    runs-on: ubuntu-24.04
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false
      - run: bash scripts/runs-report.sh "$GITHUB_REPOSITORY"
        env:
          GH_TOKEN: ${{ github.token }}
```

If the script finds a problem, this run fails too, and the next report shows it. That's normal. `runner-check.sh` doesn't work here, because the token of a workflow can't see the runners.

## See also

- [Health Checks](../health-checks/index.md)
- [Save the settings](../backup-restore/index.md#save-the-settings)
