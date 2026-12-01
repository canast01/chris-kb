---
tags:
  - github-actions
  - operations
---
# GitHub Actions — Backup & Restore

```bash
# Mirror repository to backup location
git remote add backup git@backup-gitlab.example.com:org/repo.git
git push backup --mirror

# Automate daily mirror
cat > /usr/local/bin/github-repo-mirror.sh <<'EOF'
#!/bin/bash
set -euo pipefail
REPOS=(
  "git@github.com:org/infra.git"
  "git@github.com:org/app.git"
)
BACKUP_DIR="/backups/github"

for repo in "${REPOS[@]}"; do
  name=$(basename "$repo" .git)
  if [ -d "$BACKUP_DIR/$name.git" ]; then
    git -C "$BACKUP_DIR/$name.git" fetch --all
  else
    git clone --mirror "$repo" "$BACKUP_DIR/$name.git"
  fi
done
EOF
chmod +x /usr/local/bin/github-repo-mirror.sh
echo "0 2 * * * /usr/local/bin/github-repo-mirror.sh" | crontab -
```


```text title="Expected output"
Enumerating objects: 1247, done.
Counting objects: 100% (1247/1247), done.
Delta compression using up to 8 threads: 100%
Compressing objects: 100% (892/892), done.
Writing objects: 100% (1247/1247), 156.3 MiB | 8.2 MiB/s, done.
Total 1247 (delta 445), reused 1247 (delta 445), pack-reused 0
Cloning into bare repository '/backups/github/infra.git'...
remote: Enumerating objects: 3892, done.
remote: Counting objects: 100% (3892/3892), done.
remote: Compressing objects: 100% (2156/2156), done.
Receiving objects: 100% (3892/3892), 287.4 MiB | 12.1 MiB/s, done.
Resolving deltas: 100% (1456/1456), done.
Fetching all remotes for /backups/github/app.git
From github.com:org/app
 * [new branch]      develop    -> origin/develop
 * [new branch]      main       -> origin/main
crontab: installing new crontab
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `fatal: Could not read from remote repository. Please make sure you have the correct access rights and the repository exists.` | Verify SSH key is loaded with `ssh-add -l` and has access to both GitHub and backup-gitlab.example.com. |
    | `fatal: destination path '/backups/github/infra.git' already exists and is not an empty directory.` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `crontab: no changes made to crontab` | Append to the existing crontab using `(crontab -l; echo "0 2 * * * /usr/local/bin/github-repo-mirror.sh") | crontab -` instead of piping directly. |
```bash
# Recreate secrets from source systems
# SSH deploy keys — from control node
gh secret set DEPLOY_SSH_KEY < ~/.ssh/deploy_ed25519

# AWS credentials — from IAM (or use OIDC — no secret needed)
gh secret set AWS_ACCESS_KEY_ID --body "$AWS_ACCESS_KEY_ID"
gh secret set AWS_SECRET_ACCESS_KEY --body "$AWS_SECRET_ACCESS_KEY"

# Vault token — from HashiCorp Vault
gh secret set VAULT_TOKEN --body "$(vault token create -field=token -policy=github-actions)"

# Slack bot token — from Slack app settings
gh secret set SLACK_BOT_TOKEN --body "$SLACK_BOT_TOKEN"
```

```text title="Expected output"
✓ Set Actions secret <NAME> for <owner>/<repo>   (one line per gh secret set)
See https://cli.github.com/manual/gh_secret_set
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: authentication required` | Run `gh auth login` and authenticate with a GitHub token that has `admin:repo_hook` permissions. |
    | `Error: Could not authenticate with Vault` | Ensure `VAULT_ADDR` and `VAULT_TOKEN` environment variables are set and the Vault instance is reachable. |
    | `Error: variable is empty or unset` | Export the environment variable (e.g., `export AWS_ACCESS_KEY_ID=...`) before running the script, or use `--body` with a literal value instead of variable expansion. |
```bash
# Create environment
gh api --method PUT repos/ORG/REPO/environments/production \
  --field wait_timer=0 \
  --field prevent_self_review=true

# Add required reviewers
gh api --method PUT repos/ORG/REPO/environments/production \
  -f 'reviewers[][type]=User' -F 'reviewers[][id]=123'

# Set environment secrets
gh secret set PROD_DB_PASSWORD --env production --body "$PROD_DB_PASSWORD"
```

```text title="Expected output"
Each PUT prints the environment object (JSON); gh secret set prints: ✓ Set Actions secret PROD_DB_PASSWORD for <owner>/<repo>
See https://docs.github.com/en/rest/deployments/environments and https://cli.github.com/manual/gh_secret_set
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `HTTP 404: Not Found (repository)` | Verify the organization and repository names are correct and you have access; use `gh repo view ORG/REPO` to confirm. |
    | `authentication required` | Ensure you are authenticated with `gh auth login` and have `repo` and `admin:org_hook` scopes enabled. |
    | `invalid value for 'id': not an integer` | Replace the reviewer ID with a valid GitHub user ID (e.g., `12345` instead of a username); use `gh api users/USERNAME --jq .id` to look it up. |
```bash
# Get registration token
REG_TOKEN=$(gh api --method POST repos/ORG/REPO/actions/runners/registration-token | jq -r .token)

# Re-register runner
cd /home/github-runner/actions-runner
./config.sh \
  --url https://github.com/ORG/REPO \
  --token "$REG_TOKEN" \
  --name "prod-runner-01" \
  --labels "self-hosted,linux,prod" \
  --unattended

# Start service
sudo ./svc.sh install
sudo ./svc.sh start
```

```text title="Expected output"
Output varies; see https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/configure-the-application
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `HTTP 404: Not Found` | Verify the organization and repository names; creating a registration token requires admin access to the repository (https://docs.github.com/en/rest/actions/self-hosted-runners). |
    | `sudo: ./svc.sh: command not found` | Ensure you are in the `/home/github-runner/actions-runner` directory before running the service commands, or use the full path `sudo /home/github-runner/actions-runner/svc.sh`. |
    | `Error: Runner already exists with name 'prod-runner-01'` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |
```bash
# Export org-level secrets (names only)
gh secret list --org ORG > org-secret-names.txt

# Export org-level workflow files (stored in .github repo)
git clone git@github.com:ORG/.github.git /backups/github/org-github-repo

# Export runner groups
gh api orgs/ORG/actions/runner-groups | jq '.runner_groups[]' > runner-groups.json
```

```text title="Expected output"
(no terminal output — results are written to org-secret-names.txt, /backups/github/org-github-repo and runner-groups.json; git clone prints progress)
```

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

participant "Source\n(GitHub Actions)" as SRC
participant "Backup Engine" as ENG
participant "Target / Vault" as TGT

SRC -> ENG: Verify
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done

@enduml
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
- [GitHub Actions — Health Checks](../health-checks/)
- [GitHub Actions — Common Issues](../../troubleshooting/common-issues/)
