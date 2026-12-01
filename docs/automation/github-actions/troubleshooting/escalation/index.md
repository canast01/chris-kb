---
tags:
  - github-actions
  - troubleshooting
search:
  boost: 1.5
description: "GitHub Actions escalation: when to escalate to GitHub Enterprise Support, how to collect runner diagnostics, how to open a support case, and internal..."
---
# GitHub Actions — Escalation

<div class="kb-summary">
GitHub Actions escalation: when to escalate to GitHub Enterprise Support, how to collect runner diagnostics, how to open a support case, and internal escalation path for workflow and runner failures.

*Applies to: GitHub Actions (cloud + self-hosted runners)*
</div>

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "On-Call Engineer" as ENG
participant "GitHub Actions\nSystem" as SYS
participant "Vendor Support" as SUP

ENG -> SYS: Severity Levels
SYS --> ENG: Output
ENG -> SYS: Pre-Escalation Triage Checklist
SYS --> ENG: Output
ENG -> SYS: Step-by-Step Data Collection
SYS --> ENG: Output
ENG -> SUP: Escalate with diagnostic bundle
SUP --> ENG: Case / resolution path

@enduml
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- **Access:** Repository admin or org owner access; for Enterprise support, account admin access to the GitHub Enterprise contract
- **Gather first:** run ID, workflow name, runner name, and exact error message from the failed job log
- **Scope:** confirm whether the issue affects a single workflow, all workflows on one runner, or all runners org-wide
- **Platform check:** always check `githubstatus.com` before escalating — GitHub incidents account for many runner and API failures
- **Logging:** enable step debug logging first (`ACTIONS_STEP_DEBUG` = `true` as a secret or variable) to capture detailed output

---

## Severity Levels

| Severity | Definition | Escalation Path |
|---|---|---|
| Critical | CI/CD completely blocked for production deployments; secret leak suspected | Immediate: platform team + GitHub Enterprise support by phone |
| High | All self-hosted runners offline; OIDC auth broken for all workflows | Same day: platform team → open GitHub Enterprise case |
| Medium | Single runner type failing; specific workflow failing consistently | Next business day: automation team investigation |
| Low | Intermittent runner timeout; occasional step failure with clear retry | Team: investigate with step debug logging |

## Pre-Escalation Triage Checklist

Run through this before opening a GitHub Enterprise support case.

| Check | Command / Action | Expected |
|---|---|---|
| GitHub platform status | `curl https://www.githubstatus.com/api/v2/status.json \| jq '.status'` | `description: "All Systems Operational"` |
| GitHub Actions status | Check githubstatus.com → Actions component | No active incident |
| Issue affects all runners | Test with a minimal workflow on a different runner label | If only one runner, it is a runner issue |
| Minimal workflow reproduces issue | Create a 3-step test workflow and trigger manually | Confirm if issue is workflow-specific or runner-global |
| Runner registration valid | Organization Settings → Actions → Runners | Runner shows "Active" or "Idle" (not "Offline") |
| Runner version current | Compare `./config.sh --version` to github.com/actions/runner/releases | Runners not updated within 63 days of a new version stop receiving jobs (https://docs.github.com/en/actions/reference/runners/self-hosted-runners) |
| OIDC token endpoint reachable | Check workflow has `id-token: write` permission | OIDC requires explicit permission declaration |

---

## Step-by-Step Data Collection

Collect all of the following before opening a support case.

### 1. Get the failing run details

```bash
# Install GitHub CLI if not present: https://cli.github.com/
gh auth login

# View run details and logs for a specific run ID
gh run view <run-id> --log

# Download the full log archive for a run (gh run download fetches artifacts, not logs)
gh api repos/{owner}/{repo}/actions/runs/<run-id>/logs > run-logs-$(date +%F).zip

# List recent failed runs for a repository
gh run list --status failure --limit 20
```


```text title="Expected output"
Output varies; see https://cli.github.com/manual/gh_auth_login , https://cli.github.com/manual/gh_run_view and https://cli.github.com/manual/gh_run_list
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `authentication required` | Run `gh auth login` first to authenticate with GitHub. |
    | `HTTP 404: Not Found` | Verify the run ID exists and you have access to the repository with `gh run list`. |
    | `permission denied while trying to connect to the Docker daemon` | This is a workflow runtime issue, not a CLI issue; check the run logs with `gh run view <run-id> --log` to see the actual failure in the Actions environment. |
### 2. Collect self-hosted runner diagnostics

```bash
# Runner diagnostics are in _diag/ under the runner install directory
ls -la /opt/actions-runner/_diag/

# Collect the most recent runner log files
ls -lt /opt/actions-runner/_diag/ | head -10
mkdir -p /tmp/runner-diag-$(date +%F) && cp /opt/actions-runner/_diag/*.log /tmp/runner-diag-$(date +%F)/

# Get runner registration info (includes runner ID and org)
cat /opt/actions-runner/.runner

# Check runner service status (Linux)
sudo systemctl status actions.runner.*.service

# Check runner service status (macOS)
launchctl list | grep actions.runner

# Get runner application version
/opt/actions-runner/config.sh --version
```


```text title="Expected output"
Output varies: _diag/ holds Runner_*.log and Worker_*.log files named with a UTC timestamp; .runner is the runner's JSON registration file; config.sh --version prints the version number. See https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/monitor-and-troubleshoot
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `cat: /opt/actions-runner/.runner: No such file or directory` | Verify the runner is installed in /opt/actions-runner and re-run the installation script if the directory is missing. |
    | `sudo: systemctl: command not found` | Use `launchctl list | grep actions.runner` on macOS instead, or verify systemd is available on Linux systems. |
### 3. Collect OIDC configuration (for OIDC/cloud auth issues)

```bash
# Check OIDC subject customization for the repo
gh api /repos/{owner}/{repo}/actions/oidc/customization/sub

# Check org-level OIDC subject claim template
gh api /orgs/<org>/actions/oidc/customization/sub

# Verify the workflow has correct permissions
grep -A5 'permissions:' .github/workflows/failing-workflow.yml
```


```text title="Expected output"
Each call returns the subject claim template, e.g. {"use_default": false, "include_claim_keys": ["repo", "context"]} (the org endpoint returns "include_claim_keys" and "use_immutable_subject", without "use_default"); see https://docs.github.com/en/rest/actions/oidc
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `HTTP 404: Not Found` | Verify the repository slug format is correct and the repo exists with `gh repo view {owner}/{repo}`. |
    | `Error: Not enough permissions to access this endpoint` | Ensure your GitHub token has `admin:org_hook` and `repo` scopes by running `gh auth status`. |
### 4. Export audit log (Enterprise only)

```bash
# Export last 100 audit log entries (requires org admin or enterprise admin)
gh api "/orgs/{org}/audit-log?phrase=action:workflows&per_page=100" \
  --paginate | python3 -c "import sys,json; [print(json.dumps(e)) for e in json.load(sys.stdin)]" \
  > audit-log-$(date +%F).jsonl
```


```text title="Expected output"
(no terminal output — one JSON event per line is written to the .jsonl file; workflows events include workflows.created_workflow_run, workflows.completed_workflow_run, workflows.approve_workflow_job, workflows.disable_workflow); see https://docs.github.com/en/enterprise-cloud@latest/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/audit-log-events-for-your-organization
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: Unauthorized (HTTP 403)` | Verify your GitHub token has `admin:org_hook` and `read:org` scopes, or request org admin to grant audit log access. |
    | `jq: parse error: Invalid JSON text at line 1` | Remove the `python3` JSON processor and use `gh api --jq '.[] | @json'` instead for cleaner parsing. |
    | `No such file or directory` | Ensure the output directory exists and you have write permissions; create it with `mkdir -p logs/` before running the command. |
### 5. Write the timeline

Create a plain text file:

```text
GitHub org / repo: myorg/myrepo
Runner label: self-hosted, linux, x64
Runner hostname: runner-001.example.com
Runner version: <output of ./config.sh --version, e.g. 2.338.2>

Issue first observed: 2026-06-15 10:30 UTC
Last known good run: 2026-06-15 09:00 UTC
Workflow: deploy-production.yml (Job: build)
Run ID: 9876543210

Error message:
  Error: Process completed with exit code 1
  ##[error]Runner received signal: SIGTERM

Changes in 24h before issue:
  - Runner host OS updated (Ubuntu 22.04 kernel update applied)
  - No workflow changes

Blast radius:
  - All jobs on self-hosted runners are failing
  - GitHub-hosted runner jobs are not affected
```

---

## How to Open a GitHub Enterprise Support Case

1. Go to **support.github.com** and sign in with your Enterprise account.
   - If you cannot access the portal: contact your GitHub account manager to verify your Enterprise entitlement.

2. Click **Open a new ticket**.

3. Under **Product area**, select **Actions** for runner or workflow issues.

4. Under **Priority**, select:
   - **Urgent**: CI/CD completely blocked for production; security incident involving secrets
   - **High**: All runners offline; OIDC broken for the organisation
   - **Normal**: Single workflow or runner type failing
   - **Low**: Questions, feature requests, documentation issues

5. In the **Subject** field, write one sentence: `GitHub Actions self-hosted runner [runner-name] exiting with SIGTERM since [date/time] — all jobs failing`.

6. In the **Description**, paste:
   - GitHub org name and runner hostname
   - Failing run IDs (at least 3 examples)
   - Runner version and OS
   - Timeline (from step 5 above)
   - The `_diag/` log contents

7. Under **Attachments**, upload:
   - Runner diagnostic logs from `_diag/`
   - Workflow YAML file (`failing-workflow.yml`)
   - Run log archive (`gh api repos/{owner}/{repo}/actions/runs/<run-id>/logs`)
   - Audit log export (if OIDC or secret issue)

8. Click **Submit**. You will receive a ticket number by email.

---

## Escalation Path

![GitHub Actions — Escalation — Diagram](../../../../assets/automation-github-actions-troubleshooting-escalation-diagram.svg)

---

## What NOT to Do

| Do NOT do this | Why | What to do instead |
|---|---|---|
| Rotate organisation secrets during an active incident | All in-flight workflows will fail immediately with auth errors | Only rotate after confirming the exact secret affected; communicate the outage window |
| Force-cancel all running jobs without notifying teams | May corrupt state in downstream systems (deployments, database migrations) | Identify which jobs are safe to cancel; cancel only after team review |
| Enable `ACTIONS_STEP_DEBUG` on production workflows permanently | Leaks environment variables and sensitive inputs to logs | Enable only for isolated debug runs; remove the secret immediately after |
| Downgrade the runner binary manually | Automatic updates will re-upgrade it, and a runner more than 63 days behind a new release stops receiving jobs | To control updates, register with `./config.sh ... --disableupdate` and update within 63 days (https://docs.github.com/en/actions/reference/runners/self-hosted-runners) |

---

## Useful Commands for Case Updates

```bash
# Confirm current GitHub platform status (include in every case update)
curl -s https://www.githubstatus.com/api/v2/components.json | \
  python3 -c "import sys,json; [print(f'{c[\"name\"]}: {c[\"status\"]}') for c in json.load(sys.stdin)['components']]"

# Get all failed runs in the last 24 hours across a repository
gh run list --status failure --created ">=2026-06-14" --json databaseId,displayTitle,conclusion,createdAt | \
  python3 -m json.tool

# Check if runner is receiving dispatched jobs
gh api /orgs/{org}/actions/runners --jq '.runners[] | {id, name, status, busy}'

# View specific step failure in a run
gh run view <run-id> --job <job-id> --log | grep -A10 "Error\|##\[error\]"

# Check workflow permissions
gh api /repos/{owner}/{repo}/actions/permissions/workflow

# List org-level secrets (names only, not values)
gh secret list --org {org}
```


```text title="Expected output"
Output varies. The status script prints one "<component>: <status>" line per component; /repos/{owner}/{repo}/actions/permissions/workflow returns {"default_workflow_permissions": "read", "can_approve_pull_request_reviews": true}; gh secret list --org prints NAME, UPDATED, VISIBILITY columns.
See https://docs.github.com/en/rest/actions/permissions and https://cli.github.com/manual/gh_secret_list
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `gh: command not found` | Install GitHub CLI with `brew install gh` (macOS) or `apt-get install gh` (Linux), then authenticate with `gh auth login`. |
    | `HTTP 401: Bad credentials` | Verify your GitHub token is valid and has `repo` and `admin:org_hook` scopes by running `gh auth status`. |
    | `jq: command not found` | Install jq with `brew install jq` (macOS) or `apt-get install jq` (Linux) for JSON filtering support. |
---

## See also

- [GitHub Actions — Diagnostics](../diagnostics/)
- [GitHub Actions — Common Issues](../common-issues/)

---

## Verify resolution

- Confirm a re-triggered run on the affected runner completes successfully
- Check `_diag/` logs on the runner — no `Error` or `SIGTERM` entries during the new run
- Verify the specific job that was failing (build, deploy, test) passes end-to-end
- Monitor for 2–3 runs to confirm the fix is stable before removing any workarounds
