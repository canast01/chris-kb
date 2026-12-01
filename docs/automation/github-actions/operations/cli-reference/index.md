---
tags:
  - github-actions
  - operations
---
# GitHub Actions — CLI Reference

```bash
# macOS
brew install gh

# RHEL / Rocky / Fedora (DNF4; DNF5 uses "dnf config-manager addrepo --from-repofile=...")
sudo dnf install 'dnf-command(config-manager)'
sudo dnf config-manager --add-repo https://cli.github.com/packages/rpm/gh-cli.repo
sudo dnf install gh

# Ubuntu / Debian (official repository)
(type -p wget >/dev/null || (sudo apt update && sudo apt install wget -y)) \
  && sudo mkdir -p -m 755 /etc/apt/keyrings \
  && out=$(mktemp) && wget -nv -O$out https://cli.github.com/packages/githubcli-archive-keyring.gpg \
  && cat $out | sudo tee /etc/apt/keyrings/githubcli-archive-keyring.gpg > /dev/null \
  && sudo chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg \
  && sudo mkdir -p -m 755 /etc/apt/sources.list.d \
  && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null \
  && sudo apt update \
  && sudo apt install gh -y

# Verify
gh --version
gh auth login
```


```text title="Expected output"
Output varies by package manager; gh --version prints the installed release (v2.106.0 is the latest as of 2026-11-25, https://github.com/cli/cli/releases); see https://github.com/cli/cli/blob/trunk/docs/install_linux.md
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to cli.github.com port 443: Connection refused` | Verify network connectivity and check if the GitHub CLI repository is accessible from your environment. |
    | `E: Unable to locate package gh` | Run `apt update` before `apt install gh` to refresh the package cache. |
    | `error: failed to authenticate git credential` | Complete `gh auth login` with valid GitHub credentials before attempting to use authenticated git operations. |
```bash
# List environments
gh api repos/OWNER/REPO/environments | jq '.environments[].name'

# Create environment
gh api --method PUT repos/OWNER/REPO/environments/staging

# Create with wait timer (in minutes)
gh api --method PUT repos/OWNER/REPO/environments/production \
  --field wait_timer=5

# View environment details
gh api repos/OWNER/REPO/environments/production | jq .
```

```text title="Expected output"
"development"
"staging"
"testing"
(each PUT prints the created/updated environment object, same shape as below)
{
  "id": 398432891,
  "node_id": "MDExOkVudmlyb25tZW50Mzk4NDMyODkx",
  "name": "production",
  "url": "https://api.github.com/repos/acme-corp/deploy-service/environments/production",
  "state": "available",
  "created_at": "2024-01-15T09:22:14Z",
  "updated_at": "2024-01-15T09:22:14Z",
  "protection_rules": [
    {
      "id": 5891234,
      "type": "wait_timer",
      "wait_timer": 5
    }
  ],
  "deployment_branch_policy": null
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `HTTP 404: Not Found` | Verify OWNER and REPO values match your GitHub repository path exactly (case-sensitive). |
    | `HTTP 403: Forbidden` | Ensure your GitHub token has `repo` scope and admin access to the target repository. |
    | `parse error: Cannot index number with string "environments"` | The API response is not an array; check that the endpoint returns an object with an `environments` key, or remove the array indexing from the jq filter. |
```bash
# List runners
gh api repos/OWNER/REPO/actions/runners | jq '.runners[] | {id, name, status, labels}'
gh api orgs/ORG/actions/runners | jq '.runners[]'

# Get runner registration token
gh api --method POST repos/OWNER/REPO/actions/runners/registration-token \
  | jq -r .token

# Get runner removal token
gh api --method POST repos/OWNER/REPO/actions/runners/remove-token \
  | jq -r .token

# List runner groups (org)
gh api orgs/ORG/actions/runner-groups | jq '.runner_groups[] | {id, name, visibility}'

# Delete an offline runner
RUNNER_ID=123
gh api --method DELETE repos/OWNER/REPO/actions/runners/$RUNNER_ID
```

```text title="Expected output"
{
  "id": 456,
  "name": "ubuntu-runner-01",
  "status": "online",
  "labels": [
    {
      "id": 1,
      "name": "self-hosted",
      "type": "read-only"
    },
    {
      "id": 2,
      "name": "linux",
      "type": "read-only"
    }
  ]
}
{
  "id": 789,
  "name": "macos-runner-02",
  "status": "offline",
  "labels": [...]
}
...

LLBF3JGZDX3P5PMEXLND6TS6FCWO6

(remove token: same format)

{
  "id": 1,
  "name": "Default",
  "visibility": "all",
  "allows_public_repositories": true
}
{
  "id": 2,
  "name": "Private-Only",
  "visibility": "private",
  "allows_public_repositories": false
}

(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `HTTP 401: Unauthorized` | Ensure your GitHub CLI token has `admin:org` or `repo` scope by running `gh auth status` and re-authenticating with `gh auth login`. |
    | `jq: error (at <stdin>:0): Cannot index null with string "runners"` | Verify OWNER/REPO/ORG values are correct and the runner exists before querying. |
```bash
# List artifacts for a run
gh api repos/OWNER/REPO/actions/runs/RUN_ID/artifacts | jq '.artifacts[]'

# Download artifact
gh run download RUN_ID --name artifact-name --dir /tmp/

# Delete artifact
gh api --method DELETE repos/OWNER/REPO/actions/artifacts/ARTIFACT_ID

# List and delete expired artifacts (bulk cleanup)
gh api repos/OWNER/REPO/actions/artifacts | \
  jq -r '.artifacts[] | select(.expired == true) | .id' | \
  while read id; do
    gh api --method DELETE repos/OWNER/REPO/actions/artifacts/$id
    echo "Deleted artifact $id"
  done
```

```text title="Expected output"
{
  "id": 1847293847,
  "node_id": "MDg6QXJ0aWZhY3QxODQ3MjkzODQ3",
  "name": "build-output",
  "size_in_bytes": 2457600,
  "url": "https://api.github.com/repos/acme-corp/deploy-service/actions/artifacts/1847293847",
  "archive_download_url": "https://api.github.com/repos/acme-corp/deploy-service/actions/artifacts/1847293847/zip",
  "expired": false,
  "created_at": "2024-01-15T09:42:31Z",
  "updated_at": "2024-01-15T09:42:31Z",
  "expires_at": "2024-04-14T09:42:31Z"
}
{
  "id": 1847293848,
  "name": "test-reports",
  "size_in_bytes": 512000,
  "expired": true,
  "created_at": "2023-12-01T14:22:15Z",
  "expires_at": "2024-01-14T14:22:15Z"
}
Deleted artifact 1847293848
Deleted artifact 1847293849
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `HTTP 404: Not Found` | Verify OWNER, REPO, and RUN_ID are correct and the run exists in your repository. |
    | `gh: could not authenticate` | Ensure you are logged in with `gh auth login` and have `repo` scope permissions. |
```bash
# List caches
gh cache list
gh cache list --sort size_in_bytes --order desc

# Delete a specific cache (by ID or key)
gh cache delete CACHE_ID_OR_KEY

# Delete all caches for a branch
gh cache delete --all --ref refs/heads/feature/my-branch

# View cache usage
gh api repos/OWNER/REPO/actions/cache/usage | jq .
```

```text title="Expected output"
gh cache list columns: ID, KEY, SIZE, CREATED, ACCESSED (https://cli.github.com/manual/gh_cache_list)
gh cache delete --all prints the number of caches deleted (https://cli.github.com/manual/gh_cache_delete)
{
  "full_name": "octo-org/Hello-World",
  "active_caches_size_in_bytes": 2322142,
  "active_caches_count": 3
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: resource not found` | Verify the cache exists by running `gh cache list` and use the exact ID or key from the output. |
    | `gh: authentication required` | Ensure you are authenticated with `gh auth login` and have `repo` scope permissions. |
```bash
# Actions usage for the org (enhanced billing platform usage report)
gh api organizations/ORG/settings/billing/usage \
  | jq '[.usageItems[] | select(.product | ascii_downcase == "actions")]'

# Per-repo cache usage
gh api repos/OWNER/REPO/actions/cache/usage | jq .
```

```text title="Expected output"
[
  {
    "date": "2023-08-01",
    "product": "Actions",
    "sku": "Actions Linux",
    "quantity": 100,
    "unitType": "minutes",
    "pricePerUnit": 0.008,
    "grossAmount": 0.8,
    "discountAmount": 0,
    "netAmount": 0.8,
    "organizationName": "GitHub",
    "repositoryName": "github/example"
  }
]
{
  "full_name": "octo-org/Hello-World",
  "active_caches_size_in_bytes": 2322142,
  "active_caches_count": 3
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `HTTP 404: Not Found` on the billing usage endpoint | Replace `ORG` with your organization name and check the endpoint requirements at https://docs.github.com/en/rest/billing/usage. |
    | `HTTP 403: Resource not accessible by integration` | Ensure your GitHub token has `admin:org_hook` and `read:org` scopes, or use `gh auth login` to re-authenticate with proper permissions. |
```bash
# Find all failed runs in the last 7 days
gh run list --status failure --json databaseId,name,createdAt \
  | jq --arg cutoff "$(date -d '7 days ago' +%Y-%m-%dT%H:%M:%SZ)" \
    '.[] | select(.createdAt > $cutoff)'

# Trigger deploy workflow for current branch
gh workflow run deploy.yml --ref "$(git branch --show-current)"

# Watch most recent run until completion
gh run watch $(gh run list --limit 1 --json databaseId -q '.[0].databaseId')

# Bulk re-run all failed jobs across recent runs
gh run list --status failure --json databaseId -q '.[].databaseId' | \
  xargs -I{} gh run rerun {} --failed
```

```text title="Expected output"
Output varies; see https://cli.github.com/manual/gh_run_list and https://cli.github.com/manual/gh_workflow_run
```

```yaml
# Workflow-level env
env:
  NODE_ENV: production
  APP_VERSION: ${{ github.sha }}

jobs:
  deploy:
    runs-on: ubuntu-24.04
    env:
      DEPLOY_TARGET: prod-cluster   # job-level override

    steps:
      - name: Set dynamic variable
        run: echo "TIMESTAMP=$(date +%s)" >> "$GITHUB_ENV"

      - name: Use it in next step
        run: echo "Built at $TIMESTAMP"

      - name: Set step output
        id: build
        run: echo "image-tag=ghcr.io/org/app:${{ github.sha }}" >> "$GITHUB_OUTPUT"

      - name: Use step output
        run: docker pull ${{ steps.build.outputs.image-tag }}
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
- [GitHub Actions — Scripts](../scripts/)
- [GitHub Actions — Health Checks](../health-checks/)
