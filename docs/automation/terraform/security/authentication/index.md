---
tags:
  - security
  - terraform
description: "Log in to AWS, Azure, Google Cloud and vSphere from Terraform without fixed keys in the code, on your computer and in GitHub Actions."
---
# Terraform — Authentication

<div class="kb-summary">
Let Terraform log in without keys that can be stolen.

*Applies to: Terraform 1.17 (checked with 1.17.3). Most of it is true from 1.11 on*
</div>

```d2
direction: right
g: "GitHub job"
c: "Your cloud"
t: "Terraform"
g -> c: "Who I am"
c -> t: "Login for\n1 hour"
```

!!! note "What was checked"
    The facts come from [HashiCorp's Terraform documentation](https://developer.hashicorp.com/terraform), read in December 2026. The commands for state, plans and workspaces, and both scripts, were tested with Terraform 1.17.3 and small local examples. **Nothing was run against a real cloud or vCenter.**

## Before you begin

- **Access:** an administrator of your cloud, for the roles
- **Changes:** test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## The Order

Use the first one that works for you:

1. **A short login that's made for each run:** single sign-on on your computer, OIDC in a pipeline, or the role of the server
2. **A secret from a secrets manager,** read at the start
3. **A fixed key,** only if nothing else works. Limit its rights, and change it regularly

Never write a login in a `.tf` or `.tfvars` file. Git keeps it forever.

## On Your Computer

=== "AWS"

    ```bash
    aws sso login --profile <profile>
    export AWS_PROFILE=<profile>
    aws sts get-caller-identity
    ```

=== "Azure"

    ```bash
    az login
    export ARM_SUBSCRIPTION_ID=<subscription_id>
    az account show
    ```

=== "Google Cloud"

    ```bash
    gcloud auth application-default login
    ```

=== "vSphere"

    ```bash
    export VSPHERE_SERVER=<vcenter> VSPHERE_USER=<service_account>
    read -rs VSPHERE_PASSWORD && export VSPHERE_PASSWORD
    ```

    `read -rs` keeps the password out of your history. Don't set `allow_unverified_ssl = true`. Add your company's CA to your computer.

**Always check who you are before you apply.** The third line for AWS and Azure does that.

## GitHub Without Fixed Keys

GitHub proves to your cloud which repository is running. The cloud then gives a login for a short time. There's no key that someone can steal.

### AWS

1. In IAM, add the identity provider `token.actions.githubusercontent.com` with the audience `sts.amazonaws.com`.
2. Create a role with this trust policy:

    ```json
    {
      "Version": "2012-10-17",
      "Statement": [{
        "Effect": "Allow",
        "Principal": {
          "Federated": "arn:aws:iam::<account_id>:oidc-provider/token.actions.githubusercontent.com"
        },
        "Action": "sts:AssumeRoleWithWebIdentity",
        "Condition": {
          "StringEquals": {
            "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
            "token.actions.githubusercontent.com:sub": "repo:<org>/<repo>:environment:production"
          }
        }
      }]
    }
    ```

3. Use the role in the workflow. See the [full example](../../deploy/index.md#use-github). It needs `id-token: write`.

The `sub` line decides **who may use the role**:

| Job | `sub` |
|---|---|
| In the environment `production` | `repo:<org>/<repo>:environment:production` |
| On the `main` branch, without an environment | `repo:<org>/<repo>:ref:refs/heads/main` |
| In a pull request | `repo:<org>/<repo>:pull_request` |

!!! note "Newer repositories look different"
    In repositories created after 15 July 2026, the names have a number: `repo:<org>@<org_id>/<repo>@<repo_id>:...`. If you get `Not authorized to perform sts:AssumeRoleWithWebIdentity`, check this first.

Don't use `*` here for a role that can change something.

### Azure

1. Create an app registration, or a managed identity, and add a *federated credential* for your repository and environment.
2. Give it the smallest role that works, on the smallest scope.
3. In the workflow, set these. They aren't secrets:

    ```yaml
    env:
      ARM_USE_OIDC: "true"
      ARM_USE_AZUREAD: "true"
      ARM_CLIENT_ID: <client_id>
      ARM_TENANT_ID: <tenant_id>
      ARM_SUBSCRIPTION_ID: <subscription_id>
    ```

## Change a Fixed Key

1. Create a second key.
2. Put it into your secrets manager or pipeline.
3. Run a plan. It must work.
4. Turn off the old key, and wait a day.
5. Delete the old key.

If a key was ever in Git, it's stolen. Change it **now**. Deleting the file doesn't help.

## Verify

- There are no fixed cloud keys in your pipeline's secrets
- The role doesn't work from another branch or repository. Test it
- There's no login in the code: search the Git history with a tool such as `gitleaks`

## See also

- [Access control](../access-control/index.md)
- [GitHub: OIDC with AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)
- [Azure provider: OIDC](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/guides/service_principal_oidc)
