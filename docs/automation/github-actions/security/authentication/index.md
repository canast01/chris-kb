---
tags:
  - github-actions
  - security
description: "How a GitHub Actions workflow signs in: GITHUB_TOKEN, OIDC for clouds, GitHub Apps and personal access tokens, and which to choose."
---
# GitHub Actions — Authentication

<div class="kb-summary">
How a workflow signs in to GitHub, to a cloud, and to other repositories. Choose the way that stores the fewest keys.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: down
w: "What must\nthe job reach?" {shape: diamond}
g: "GITHUB_TOKEN\nmade for each job"
o: "OIDC\nno stored key"
a: "GitHub App\nshort token"
w -> g: "this repository"
w -> o: "a cloud or Vault"
w -> a: "other repositories"
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- **Access:** write access for workflows. Admin of the cloud account for OIDC
- **Changes:** a wrong trust rule can let strangers into your cloud. Let a second person check it
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

## Choose

| You need | Use | Why |
|---|---|---|
| This repository | `GITHUB_TOKEN` | GitHub makes it for each job, and it ends with the job |
| AWS, Azure, Google Cloud, Vault, PyPI, npm | **OIDC** | There is no key that someone can steal |
| Other repositories, or to start other workflows | A **GitHub App** | Its token works for 1 hour, and it doesn't belong to one person |
| Nothing else works | A *fine-grained* personal access token | Give it an end date, and only the repositories that it needs |

**Don't use *classic* tokens** if you can avoid them. They can often reach everything that the person can reach.

## The Token of the Job

You don't create it. You only say what it may do:

```yaml
permissions:
  contents: read
  issues: write
steps:
  - run: gh issue create --title "Build failed" --body "See the log"
    env:
      GH_TOKEN: ${{ github.token }}
      GH_REPO: ${{ github.repository }}
```

- **If you name one permission, all others are off**
- It ends with the job, and after 24 hours at the latest
- Every action in the job can use it, even if you don't pass it on
- A push with this token **doesn't start** other `push` workflows
- If it opens a pull request, a person must click **Approve workflows to run**

## Sign In to a Cloud without a Key

1. The job asks GitHub for a signed token. It says which repository, branch and environment it comes from.
2. The cloud checks the signature, and compares the text with your rule.
3. If it fits, the job gets access for a short time.

The job needs this line, and nothing secret:

```yaml
permissions:
  id-token: write
  contents: read
```

The most important value in your cloud rule is `sub`:

| Your job | `sub` |
|---|---|
| On the branch `main` | `repo:my-org/my-repo:ref:refs/heads/main` |
| With `environment: production` | `repo:my-org/my-repo:environment:production` |
| In a pull request | `repo:my-org/my-repo:pull_request` |

!!! danger "Be exact in the rule"
    Without a rule for `sub`, workflows of **strangers** can use your role. Also don't write `repo:my-org/my-repo:*`: then each branch and each pull request gets in. The best choice is `environment:production`, with an approval.

!!! warning "New and renamed repositories have a longer `sub`"
    Repositories made after 15 July 2026, **and repositories that were renamed or moved after that day**, have ID numbers in it: `repo:my-org@123456/my-repo@456789:ref:refs/heads/main`. If you rename a repository, its sign-in stops until you change the rule.

See the form that your repository uses:

```bash
gh api repos/OWNER/REPO/actions/oidc/customization/sub
```

`sub_claim_prefix` is the first part.

Examples: [AWS and Vault](../../architecture/integrations/index.md), [Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure), and [Google Cloud](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-google-cloud-platform).

## Other Repositories: a GitHub App

1. In the organization, go to **Settings > Developer settings > GitHub Apps**, and make an app. Give it only the rights that it needs, for example *Contents: read*.
2. Install it **only** in the repositories that you need.
3. Save the client ID as a variable, and the private key as a secret of an environment.
4. Use it:

```yaml
- uses: actions/create-github-app-token@v3
  id: app
  with:
    client-id: ${{ vars.APP_CLIENT_ID }}
    private-key: ${{ secrets.APP_PRIVATE_KEY }}
    owner: my-org
    repositories: other-repo
- uses: actions/checkout@v7
  with:
    repository: my-org/other-repo
    token: ${{ steps.app.outputs.token }}
    persist-credentials: false
```

## Verify

- [ ] No workflow has a stored cloud key: `gh secret list` shows no names such as `AWS_SECRET_ACCESS_KEY`
- [ ] A job from **another** branch can't sign in to production. Try it
- [ ] Each personal access token has an end date and an owner

## See also

- [Access Control](../access-control/index.md)
- [Hardening](../hardening/index.md)
- [GitHub: OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)
