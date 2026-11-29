---
tags:
  - github-actions
  - security
description: "GitHub Actions hardening: pinning actions to commit SHAs, restricting workflow triggers, disabling token permissions, branch protection rules, and audit..."
---
# GitHub Actions — Hardening

<div class="kb-summary">
GitHub Actions hardening: pinning actions to commit SHAs, restricting workflow triggers, disabling token permissions, branch protection rules, and audit log review.

*Applies to: GitHub Actions*
</div>

---

```d2
direction: down

minimal_permissions: "Minimal Permissions" {shape: rectangle}
branch_protection: "Branch Protection" {shape: rectangle}
hardening_reference: "Hardening Reference" {shape: rectangle}

minimal_permissions -> branch_protection: hardens
branch_protection -> hardening_reference: hardens
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Minimal Permissions

```d2
direction: right

repo: "GitHub Repository" {shape: rectangle}
branchProtect: "Branch Protection\nmain branch\nrequired status checks\nPR reviews enforced" {shape: rectangle}
workflowPerms: "Workflow permissions\ncontents: read (default)\nOverride per job only" {shape: rectangle}
actionPin: "Action pinning\nactions/checkout@SHA\nDependabot weekly updates" {shape: rectangle}
secretScan: "Secret scanning\nPush protection enabled\nAlert on commit" {shape: rectangle}
selfHostedIsolate: "Self-hosted runners\nEphemeral — fresh per run\nIsolated from production" {shape: rectangle}

repo -> branchProtect
repo -> workflowPerms
repo -> actionPin
repo -> secretScan
repo -> selfHostedIsolate
```

## Branch Protection

Require workflow checks to pass before merging and prevent force-pushes.

```bash
# Enable branch protection with required status checks
gh api --method PUT /repos/OWNER/REPO/branches/main/protection \
  --input - <<'EOF'
{
  "required_status_checks": {
    "strict": true,
    "contexts": ["build", "test"]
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
      "test"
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
    | `GraphQL: Resource not accessible by integration (403)` | Ensure the GitHub token has `admin:repo_hook` and `repo` scopes, or use a PAT with full repo permissions instead of GITHUB_TOKEN. |
    | `Not Found (404)` | Verify the repository owner and name are correct, and that the branch `main` exists in the repository. |
    | `Required status check context "build" does not exist (422)` | Add the status check context names to the repository first by running at least one workflow that reports those check names, or use only contexts that have already reported to the branch. |
## Hardening Reference

| Control | Recommendation |
|---|---|
| Token permissions | Use `permissions:` block; default to `contents: read` |
| Action pinning | Pin to SHA; use Dependabot for updates |
| Branch protection | Require status checks and PR reviews on main |
| Self-hosted runners | Isolate from production; use ephemeral runners |
| Secret scanning | Enable push protection to block commits with secrets |
| Audit log | Review `gh api --method GET /orgs/ORG/audit-log` (Enterprise Cloud) for anomalies |

```d2
direction: right

prOpen: "Developer opens PR" {shape: rectangle}
actionlint: "actionlint\nworkflow YAML lint" {shape: rectangle}
statusChecks: "Required status checks\nbuild + test jobs" {shape: rectangle}
reviewApproval: "PR review\n1 required approver" {shape: rectangle}
branchMerge: "Merge to main\nprotected branch" {shape: rectangle}
release: "Release tag pushed\nv1.2.3" {shape: rectangle}
oidcPublish: "OIDC publish\nno stored cloud secrets" {shape: rectangle}

prOpen -> actionlint
actionlint -> statusChecks
statusChecks -> reviewApproval
reviewApproval -> branchMerge
branchMerge -> release
release -> oidcPublish
```

---

## See also

- [GitHub Actions — Authentication](../authentication/)
- [GitHub Actions — Access Control](../access-control/)
- [GitHub Actions — Encryption](../encryption/)
