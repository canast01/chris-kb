---
tags:
  - github-actions
  - operations
description: "Health Checks reference covering Runner Health, Workflow Failures, Secrets and Credentials, Runner Resources."
---
# GitHub Actions — Health Checks

<div class="kb-summary">
Health Checks reference covering Runner Health, Workflow Failures, Secrets and Credentials, Runner Resources.

*Applies to: GitHub Actions*
</div>

```d2
direction: right

begin_checks: "Begin Checks" {shape: oval}
run_this_routine: "Run This Routine" {shape: rectangle}
workflow_failures: "Workflow Failures" {shape: rectangle}
secrets_and_credentials: "Secrets and Credentials" {shape: rectangle}
runner_resources: "Runner Resources" {shape: rectangle}
daily_checks: "Daily Checks" {shape: rectangle}
verify: "Verify" {shape: rectangle}
generate_report: "Generate Report" {shape: oval}

begin_checks -> run_this_routine
run_this_routine -> workflow_failures
workflow_failures -> secrets_and_credentials
secrets_and_credentials -> runner_resources
runner_resources -> daily_checks
daily_checks -> verify
verify -> generate_report
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

```bash
# 1. Runner status
gh api /repos/<owner>/<repo>/actions/runners --jq '.runners[] | {name,status,busy}'

# 2. Failed workflows (last 24h)
gh run list --status failure --limit 20

# 3. Pending runs (stuck) — flag if any >30 min old
gh run list --status queued --limit 20

# 4. Secret expiry — review in UI
# Settings → Secrets and variables → Actions → check for expiring credentials

# 5. Runner disk space — SSH to self-hosted runner
df -h /

# 6. Actions usage (organization billing usage report)
gh api /organizations/<org>/settings/billing/usage \
  --jq '.usageItems[] | select(.product | ascii_downcase == "actions")'
```


```text title="Expected output"
Output varies; see https://docs.github.com/en/rest/actions/self-hosted-runners , https://cli.github.com/manual/gh_run_list and https://docs.github.com/en/rest/billing/usage
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: repository not found` | Replace `<owner>/<repo>` with actual repository path (e.g., `myorg/myrepo`). |
    | `Error: Not Authorized to access this endpoint` | Ensure your GitHub token has `repo` and `admin:repo_hook` scopes via `gh auth refresh -s repo,admin:repo_hook`. |
    | `No space left on device` | Runner disk is full; SSH to the runner, clean old `_work/` directories or increase disk allocation. |
**List runners at the organisation level**

```bash
gh api /orgs/<org>/actions/runners --jq '.runners[] | {name,status,busy}'
```


```text title="Expected output"
{
  "name": "runner-prod-01",
  "status": "online",
  "busy": false
}
{
  "name": "runner-prod-02",
  "status": "online",
  "busy": true
}
{
  "name": "runner-staging-01",
  "status": "offline",
  "busy": false
}
{
  "name": "runner-docker-build-01",
  "status": "online",
  "busy": false
}
{
  "name": "runner-docker-build-02",
  "status": "online",
  "busy": true
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `HTTP 404: Not Found (https://api.github.com/orgs/<org>/actions/runners)` | Replace `<org>` with your actual organization name. |
    | `Must have admin or "manage runners" permissions to access this endpoint` | Ensure your GitHub token has `admin:org_hook` and `admin:org` scopes, or request elevated permissions from an org owner. |
**Check runner version (outdated runners may stop receiving jobs)**

```bash
gh api /repos/<owner>/<repo>/actions/runners --jq '.runners[] | {name,version}'
```


```text title="Expected output"
One object per runner with "name" and "version" (runner fields: id, runner_group_id, name, os, status, busy, labels, ephemeral, version); see https://docs.github.com/en/rest/actions/self-hosted-runners
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: Unauthorized` | Verify your GitHub token has `admin:org_hook` and `repo` scopes by running `gh auth status`. |
    | `HTTP 404: Not Found` | Confirm the owner and repo placeholders are replaced with actual values and the repository exists. |
**Remove a stale offline runner**

```bash
gh api --method DELETE /repos/<owner>/<repo>/actions/runners/<runner-id>
```


```text title="Expected output"
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `HTTP 404: Not Found` | Verify the runner ID exists with `gh api /repos/<owner>/<repo>/actions/runners` and confirm the owner and repo names are correct. |
    | `HTTP 403: Forbidden` | Ensure your GitHub token has `admin:org_hook` and `repo` permissions by checking `gh auth status`. |
**Verify runner labels match workflow `runs-on` values**

```bash
# Compare runner labels from API output against runs-on values in workflow files
gh api /repos/<owner>/<repo>/actions/runners --jq '.runners[] | .labels[].name' | sort -u
grep -r "runs-on:" .github/workflows/ | awk '{print $NF}' | sort -u
```


```text title="Expected output"
Output varies; see https://docs.github.com/en/rest/actions/self-hosted-runners
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: command not found` | Install the GitHub CLI with `brew install gh` (macOS) or `apt-get install gh` (Linux), then authenticate with `gh auth login`. |
    | `fatal: not a git repository` | Run the commands from the root directory of your cloned repository, or use `cd /path/to/repo` first. |
    | `HTTP 401: Bad credentials` | Re-authenticate with `gh auth logout && gh auth login` and ensure your token has `repo:read` and `admin:org_hook` scopes. |
**Key health indicators**

| Indicator | Healthy | Action Required |
|---|---|---|
| Runner status | `online` | Restart runner service on host |
| Runner busy | Some idle capacity | Add runners if all are perpetually busy |
| Runner version | Current | Update runner application on host |
| Runner labels | Match workflow `runs-on` | Fix labels or update workflow |
| Offline duration | <5 minutes | Investigate host availability |

---

## Workflow Failures

Workflow failures should be investigated promptly. Recurring failures in the same workflow indicate a systemic issue rather than a transient one.

**List recent failed runs**

```bash
gh run list --status failure --limit 20
```


```text title="Expected output"
Output varies; see https://cli.github.com/manual/gh_run_list
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: command not found` | Install the GitHub CLI with `brew install gh` (macOS) or `apt-get install gh` (Linux), then authenticate with `gh auth login`. |
    | `HTTP 401: Bad credentials` | Re-authenticate with `gh auth login` and ensure your token has `actions:read` permissions. |
    | `HTTP 403: Resource not accessible by integration` | Verify the repository is accessible and your GitHub token has sufficient permissions for the target repository. |
**View details of a specific failed run**

```bash
gh run view <run-id>
```


```text title="Expected output"
Output varies; see https://cli.github.com/manual/gh_run_view
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `HTTP 404: Not Found` | Verify the run ID is correct and exists in your repository with `gh run list`. |
    | `Error: no GitHub token found` | Authenticate with `gh auth login` or ensure the `GITHUB_TOKEN` environment variable is set. |
**View logs for a failed run**

```bash
gh run view <run-id> --log-failed
```


```text title="Expected output"
Output varies; see https://cli.github.com/manual/gh_run_view
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: the specified run was not found` | Verify the run ID is correct by listing recent runs with `gh run list`. |
    | `Error: authentication required` | Authenticate with GitHub CLI using `gh auth login` and ensure you have access to the repository. |
**List failed runs for a specific workflow**

```bash
gh run list --workflow <workflow-filename.yml> --status failure --limit 20
```


```text title="Expected output"
Output varies; see https://cli.github.com/manual/gh_run_list
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: command not found` | Install the GitHub CLI with `brew install gh` (macOS) or `apt-get install gh` (Linux), then authenticate with `gh auth login`. |
    | `HTTP 401: Bad credentials` | Re-authenticate with `gh auth logout && gh auth login` and ensure your token has `actions:read` permissions. |
    | `no workflows found` | Verify the workflow filename matches exactly (case-sensitive) and exists in `.github/workflows/` directory with `gh workflow list`. |
**Check if a workflow is disabled**

```bash
gh workflow list
```


```text title="Expected output"
Columns: NAME, STATE, ID (add --all to include disabled workflows); see https://cli.github.com/manual/gh_workflow_list
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: command not found` | Install GitHub CLI with `brew install gh` (macOS) or `apt-get install gh` (Linux), then authenticate with `gh auth login`. |
    | `HTTP 401: Unauthorized` | Re-authenticate with `gh auth login` or verify your token has `workflow` scope permissions. |
A workflow marked `disabled` will not trigger. Re-enable with `gh workflow enable <workflow-name>`.

**Key health indicators**

| Indicator | Healthy | Action Required |
|---|---|---|
| Failure rate | <5% over 7 days | Investigate recurring failures |
| Queued duration | <5 minutes | Check runner availability |
| Cancelled runs | Occasional (manual) | Investigate if systematic |
| Disabled workflows | None unexpected | Re-enable or document intentional disablement |

---

## Secrets and Credentials

Expired or missing secrets cause silent authentication failures during workflow runs. Secrets should be audited on a regular cadence.

**List secrets configured for a repository**

```bash
gh secret list
```


```text title="Expected output"
Columns: NAME, UPDATED (names only; values are never returned); see https://cli.github.com/manual/gh_secret_list
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: command not found` | Install the GitHub CLI with `brew install gh` (macOS) or `apt-get install gh` (Linux), then authenticate with `gh auth login`. |
    | `Error: SilentCommandError` | Ensure you are authenticated by running `gh auth status` and re-authenticate with `gh auth login` if needed. |
This shows secret names only — values are never returned by the API.

**List organisation-level secrets**

```bash
gh secret list --org <org>
```


```text title="Expected output"
Columns: NAME, UPDATED, VISIBILITY; see https://cli.github.com/manual/gh_secret_list
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: HTTP 404: Not Found (https://api.github.com/orgs/<org>/actions/secrets)` | Verify the organization name is correct and you have access to it with `gh auth status`. |
    | `Error: authentication required` | Authenticate with GitHub CLI using `gh auth login` and ensure your token has `admin:org_hook` scope. |
**Check environment secrets**

```bash
gh secret list --env <environment-name>
```


```text title="Expected output"
Columns: NAME, UPDATED; see https://cli.github.com/manual/gh_secret_list
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: environment not found` | Verify the environment name exists with `gh api repos/{owner}/{repo}/environments --jq '.environments[].name'`. |
    | `Error: authentication required` | Ensure you are authenticated with `gh auth login` and have appropriate permissions for the repository. |
**Identify expiring credentials (manual check)**

Navigate to **Settings → Secrets and variables → Actions** and review each secret's purpose and expected expiry date against your credential rotation schedule.

**Update a secret**

```bash
gh secret set <SECRET_NAME> --body "<new-value>"
```


```text title="Expected output"
✓ Set Actions secret <SECRET_NAME> for <owner>/<repo>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: command not found` | Install GitHub CLI with `brew install gh` (macOS) or `apt-get install gh` (Linux), then authenticate with `gh auth login`. |
    | `HTTP 404: Not Found` | Verify the repository exists and you have push access by running `gh repo view` to confirm your current repository context. |
    | `parsing failed: invalid value for '--body' flag` | Ensure the secret value is properly quoted and doesn't contain unescaped special characters; use single quotes or escape double quotes with backslashes. |
**Key health indicators**

| Indicator | Healthy | Action Required |
|---|---|---|
| Required secrets present | All expected secrets listed | Add missing secrets |
| Credential expiry | >30 days remaining | Rotate and update secret value |
| Scope | Repo or environment scoped | Audit org-level secrets for over-broad access |
| Unused secrets | None | Remove orphaned secrets |

---

## Runner Resources

Self-hosted runner hosts require adequate disk, CPU, and memory. Resource exhaustion causes job failures and may leave workspace directories filling up the disk.

**Check disk space on runner host**

```bash
df -h /
```


```text title="Expected output"
Filesystem      Size  Used Avail Use% Mounted on
/dev/sda1        50G   32G   18G  64% /
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `df: '/': No such file or directory` | Verify the mount point exists and the filesystem is mounted with `mount | grep " / "`. |
    | `Permission denied` | Run the command with appropriate privileges using `sudo df -h /` if access is restricted. |
Alert if usage exceeds 80%. Runner workspace directories at `_work/` accumulate artefacts from past runs.

**Clean up stale runner workspaces**

```bash
# List workspace directories older than 7 days
find /home/runner/_work -mindepth 1 -maxdepth 2 -type d -mtime +7

# Stop the runner service first: a folder can look old while a job is using files inside it.
# Remove stale workspaces
find /home/runner/_work -mindepth 1 -maxdepth 2 -type d -mtime +7 -exec rm -rf {} +
```


```text title="Expected output"
/home/runner/_work/repo-service/repo-service
/home/runner/_work/api-gateway/api-gateway
/home/runner/_work/data-pipeline/data-pipeline
/home/runner/_work/legacy-batch/legacy-batch
/home/runner/_work/monitoring-stack/monitoring-stack
/home/runner/_work/deprecated-tools/deprecated-tools
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `find: '/home/runner/_work/repo-service/repo-service': Permission denied` | Run the command with `sudo` or ensure the runner user has read permissions on all workspace directories. |
    | `rm: cannot remove '/home/runner/_work/api-gateway/api-gateway': Directory not empty` | Verify no active GitHub Actions jobs are using these directories before running the removal command. |
**Check runner service status**

```bash
# systemd-based runner
systemctl status actions.runner.<org>-<repo>.<runnerName>.service   # exact name: cat .service in the runner directory
```


```text title="Expected output"
Output varies; see https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/monitor-and-troubleshoot
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Unit actions.runner.<org>-<repo>.<runnerName>.service could not be found.` | Read the exact unit name from the runner's `.service` file (`cat .service`); the name is truncated if it exceeds 80 characters. |
**Check runner process is active**

```bash
ps aux | grep Runner.Listener
```


```text title="Expected output"
Output varies; see https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/monitor-and-troubleshoot
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `grep: (standard input): No such device or address` | Ensure the pipe is correctly formed and the `ps` command completes successfully before piping to `grep`. |
    | No `Runner.Listener` process listed | The runner is not running; start it with `sudo ./svc.sh start` from the runner directory. |
**Key health indicators**

| Indicator | Healthy | Action Required |
|---|---|---|
| Disk usage | <80% | Clean `_work/` directories or expand disk |
| Runner service | `active (running)` | Restart service; check logs for crash reason |
| CPU during jobs | <90% sustained | Reduce job concurrency or upgrade host |
| Memory | No OOM events | Review job resource requirements |
| Network | Low latency to GitHub | Investigate if jobs are timing out on checkout |

---

## Daily Checks

```bash
# Validate using ajv-cli: -s takes a schema FILE, so download the schema first
npm install -g ajv-cli
curl -fsSL -o github-workflow.json https://json.schemastore.org/github-workflow.json
ajv validate -s github-workflow.json -d .github/workflows/ci.yml
```


```text title="Expected output"
Output varies; see https://github.com/ajv-validator/ajv-cli (exit code 1 if a data file is invalid)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ajv: command not found` | Run `npm install -g ajv-cli` before attempting validation, or use `npx ajv` instead. |
    | `.github/workflows/ci.yml invalid` | Review the workflow file for schema violations (missing required fields, incorrect indentation, or unsupported keys) and consult the GitHub Actions workflow syntax documentation. |
### Required Status Checks

Configure branch protection to require workflow jobs to pass before merging.

```bash
# Enable branch protection with required checks via gh CLI
gh api --method PUT /repos/OWNER/REPO/branches/main/protection \
  --input - <<'EOF'
{
  "required_status_checks": {
    "strict": true,
    "contexts": ["build", "test (3.11)", "test (3.12)"]
  },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "required_approving_review_count": 1
  },
  "restrictions": null
}
EOF
```


```text title="Expected output"
{
  "url": "https://api.github.com/repos/acme-corp/deploy-service/branches/main/protection",
  "required_status_checks": {
    "url": "https://api.github.com/repos/acme-corp/deploy-service/branches/main/protection/required_status_checks",
    "strict": true,
    "contexts": [
      "build",
      "test (3.11)",
      "test (3.12)"
    ]
  },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "url": "https://api.github.com/repos/acme-corp/deploy-service/branches/main/protection/required_pull_request_reviews",
    "required_approving_review_count": 1
  },
  "restrictions": null
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `HTTP 404: Not Found` | Verify the OWNER and REPO values match your repository path exactly, and that the branch exists. |
    | `HTTP 403: Forbidden` | Ensure your GitHub token has `admin:repo_hook` and `repo` scopes, or use `gh auth login` to re-authenticate with proper permissions. |
    | `HTTP 422: Unprocessable Entity` | Confirm that all status check contexts in the "contexts" array match the exact names of checks configured in your CI/CD workflows. |
### Validating Workflows in CI

Run actionlint automatically as part of the CI pipeline.

```yaml
# .github/workflows/lint-workflows.yml
name: Lint Workflows

on:
  pull_request:
    paths:
      - '.github/workflows/**'

jobs:
  actionlint:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v7

      # rhysd/actionlint ships no action.yml; use its download script
      - name: Download actionlint
        id: get_actionlint
        run: bash <(curl https://raw.githubusercontent.com/rhysd/actionlint/main/scripts/download-actionlint.bash)
        shell: bash

      - name: Run actionlint
        run: ${{ steps.get_actionlint.outputs.executable }} -color
        shell: bash
```

### Common Validation Errors and Fixes

| Error | Cause | Fix |
|---|---|---|
| `unexpected key "enviroment"` | Typo in key name | Fix spelling — schema check catches this |
| `expression syntax error` | Malformed `${{ }}` expression | Validate expression brackets and quotes |
| `"on" is required` | Missing trigger | Add `on:` block |
| `job ID must match pattern` | Job name has spaces | Use hyphens: `my-job` not `my job` |
| `uses: action@` missing version | Unpinned action | Append version tag: `@v4` |
| Workflow never runs | `on.paths` filter mismatch | Test with `act` or temporarily broaden filter |

### Pinning Action Versions

```yaml
# Avoid using @main or @master — pin to a specific tag or SHA
steps:
  - uses: actions/checkout@v7           # semver tag (recommended)
  - uses: actions/setup-python@v7

  # For maximum security, pin to the commit SHA
  - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1
```

```yaml
# .github/dependabot.yml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
    groups:
      actions:
        patterns: ["*"]
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [GitHub Actions — Procedures](../procedures/)
- [GitHub Actions — CLI Reference](../cli-reference/)
- [GitHub Actions — Common Issues](../../troubleshooting/common-issues/)
