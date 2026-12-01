---
tags:
  - github-actions
  - operations
---
# GitHub Actions — Scripts


!!! danger "Script that copied secrets removed"
    The old script saved its **Vault token in `/tmp`**. It didn't limit who could read the file or delete it afterwards. It also put Vault's AppRole secret ID in a command. It said it **replaced** secrets, but it only **copied** the ones already in Vault to GitHub. **The old keys kept working.** If anyone used it, ask the security team to check the Vault token, the AppRole secret ID and the copied secrets. Check the access logs for Vault and GitHub too. If a secret may have been exposed, **contact the security team straight away and let them lead**. Keep the logs, and don't copy or share it. **Don't replace or delete it** until they know what uses it and have a tested plan. Use short-lived access instead of saved keys where you can. Follow the Vault and GitHub guides for your versions. Plan each replacement with its owner, test it, and confirm that the old key no longer works. This is general safety guidance.

```bash
#!/bin/bash
# audit-secrets.sh — List all secrets across repos and environments
set -euo pipefail

ORG="myorg"
OUTPUT="secret-audit-$(date +%F).csv"

echo "repo,scope,secret_name" > "$OUTPUT"

# Org-level secrets
gh api orgs/$ORG/actions/secrets | jq -r \
  '.secrets[] | "'$ORG'/org-level,org,\(.name)"' >> "$OUTPUT"

# Repo-level secrets for each repo
gh repo list $ORG --limit 200 --json name -q '.[].name' | \
  while read -r repo; do
    # Repo secrets
    gh api repos/$ORG/$repo/actions/secrets 2>/dev/null | jq -r \
      '.secrets[]? | "'$ORG'/'$repo',repo,\(.name)"' >> "$OUTPUT" || true

    # Environment secrets
    gh api repos/$ORG/$repo/environments 2>/dev/null | \
      jq -r '.environments[]?.name' | \
      while read -r env; do
        gh api repos/$ORG/$repo/environments/$env/secrets 2>/dev/null | jq -r \
          '.secrets[]? | "'$ORG'/'$repo','$env',\(.name)"' >> "$OUTPUT" || true
      done
  done

echo "Audit written to $OUTPUT"
wc -l "$OUTPUT"
```

```text title="Expected output"
Audit written to secret-audit-2025-01-15.csv
201 secret-audit-2025-01-15.csv
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: command not found` | Install the GitHub CLI with `brew install gh` (macOS) or `apt-get install gh` (Linux), then authenticate with `gh auth login`. |
    | `HTTP 403: Resource not accessible by integration` | Ensure your GitHub token has `admin:org_hook` and `repo` scopes by running `gh auth refresh -s admin:org_hook,repo`. |
    | `jq: parse error: Cannot index number with string "name"` | The API response is malformed; add error handling with `| jq -r '.secrets[]? // empty | ...'` to skip empty or non-object responses. |
```bash
#!/bin/bash
# notify-failures.sh — Check for recent failures and post to Slack
set -euo pipefail

REPO="org/infra"
SLACK_CHANNEL="#ci-alerts"
LOOKBACK_MINUTES=60

SINCE=$(date -d "$LOOKBACK_MINUTES minutes ago" +%Y-%m-%dT%H:%M:%SZ)

FAILURES=$(gh api "repos/$REPO/actions/runs?status=failure&per_page=10" | \
  jq --arg since "$SINCE" \
    '[.workflow_runs[] | select(.updated_at > $since) | {name: .name, id: .id, branch: .head_branch}]')

COUNT=$(echo "$FAILURES" | jq length)

if [ "$COUNT" -gt 0 ]; then
  MESSAGE="*$COUNT workflow failure(s) in the last ${LOOKBACK_MINUTES}m on \`$REPO\`*\n"
  while IFS= read -r run; do
    name=$(echo "$run" | jq -r .name)
    id=$(echo "$run" | jq -r .id)
    branch=$(echo "$run" | jq -r .branch)
    MESSAGE+="• $name ($branch): https://github.com/$REPO/actions/runs/$id\n"
  done < <(echo "$FAILURES" | jq -c '.[]')

  curl -s -X POST "https://slack.com/api/chat.postMessage" \
    -H "Authorization: Bearer $SLACK_BOT_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"channel\": \"$SLACK_CHANNEL\", \"text\": \"$MESSAGE\"}"
fi
```

```text title="Expected output"
Output varies: the script prints only the Slack API JSON response ("ok": true/false, channel, ts, message); see https://docs.slack.dev/reference/methods/chat.postMessage
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: command not found` | Install the GitHub CLI with `brew install gh` (macOS) or `apt-get install gh` (Linux), then authenticate with `gh auth login`. |
    | `"error": "invalid_auth", "ok": false` | Verify the `SLACK_BOT_TOKEN` environment variable is set to a valid token and has `chat:write` scope in Slack workspace settings. |
    | `jq: parse error: Invalid numeric literal at line 1 column 7` | Ensure the GitHub API response is valid JSON by checking that `gh auth status` shows you are authenticated and the repo name is correct. |
```bash
#!/bin/bash
# register-runner.sh — Register a new self-hosted runner
set -euo pipefail

REPO="${1:-org/infra}"
RUNNER_NAME="${2:-$(hostname)}"
RUNNER_LABELS="${3:-self-hosted,linux,prod}"
RUNNER_DIR="/home/github-runner/actions-runner"
RUNNER_VERSION="2.338.2"   # latest release 2026-10-26: https://github.com/actions/runner/releases

# Download runner
mkdir -p "$RUNNER_DIR" && cd "$RUNNER_DIR"
curl -O -L "https://github.com/actions/runner/releases/download/v${RUNNER_VERSION}/actions-runner-linux-x64-${RUNNER_VERSION}.tar.gz"
tar xzf "actions-runner-linux-x64-${RUNNER_VERSION}.tar.gz"

# Get registration token
REG_TOKEN=$(gh api --method POST repos/$REPO/actions/runners/registration-token | jq -r .token)

# Configure runner
./config.sh \
  --url "https://github.com/$REPO" \
  --token "$REG_TOKEN" \
  --name "$RUNNER_NAME" \
  --labels "$RUNNER_LABELS" \
  --unattended \
  --replace

# Install and start service
sudo ./svc.sh install github-runner   # optional argument = user the service runs as
sudo ./svc.sh start
sudo ./svc.sh status

echo "Runner $RUNNER_NAME registered and started."
```

```text title="Expected output"
Output varies; see https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/configure-the-application
```

```d2
direction: down

verify: "Verify" {shape: rectangle}

```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [GitHub Actions — Procedures](../procedures/)
- [GitHub Actions — CLI Reference](../cli-reference/)
- [GitHub Actions — Health Checks](../health-checks/)
