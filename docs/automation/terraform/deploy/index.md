---
tags:
  - deployment
  - terraform
search:
  boost: 1.5
description: "Set up Terraform for a team: install it, store the state safely in AWS or Azure, separate your environments, log in without fixed keys, and use GitHub."
---
# Terraform — Environment Setup

<div class="kb-summary">
Set up Terraform for a team, from the first install to safe changes in production.

*Applies to: Terraform 1.17 (checked with 1.17.3). Most of it is true from 1.11 on*
</div>

```d2
direction: right
a: "Install"
b: "Store the state"
c: "Write and plan"
d: "Review"
e: "Apply the\nsame plan"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from [HashiCorp's Terraform documentation](https://developer.hashicorp.com/terraform), read in December 2026. The commands for state, plans and workspaces, and both scripts, were tested with Terraform 1.17.3 and small local examples. **Nothing was run against a real cloud or vCenter.**

## Before you begin

- **Access:** an account that can create a storage bucket, and one that can create a small test object
- **Changes:** test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: Learn Terraform (and AWS) by Building a Dev Environment — Full Course for Beginners](https://www.youtube.com/watch?v=iRaai1IBlB0){ .md-button }
<!-- /video-link -->

## Three Words First

| Word | Meaning |
|---|---|
| **Configuration** | Your `.tf` files. They say what you want |
| **State** | Terraform's own list of what it manages. It can hold passwords |
| **Plan** | What Terraform would change to get from one to the other |

## Install It

See [Install & Upgrade](../operations/install-upgrade/index.md). Then check:

```bash
terraform version
```

## Create a Place for the State

By default, the state is a file on your computer. For a team, put it in shared storage. Then everyone sees the same list, and a lock stops two people from changing it at once.

Create this storage **by hand**, once. Turn on versions: they're your backup.

=== "AWS S3"

    ```bash
    aws s3api create-bucket --bucket <bucket> --region us-east-1
    aws s3api put-bucket-versioning --bucket <bucket> --versioning-configuration Status=Enabled
    aws s3api put-public-access-block --bucket <bucket> --public-access-block-configuration \
      BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
    ```

    In any region other than `us-east-1`, also add `--create-bucket-configuration LocationConstraint=<region>` to the first command.

    In `backend.tf`:

    ```hcl
    terraform {
      backend "s3" {
        bucket       = "<bucket>"
        key          = "network/prod.tfstate"
        region       = "us-east-1"
        encrypt      = true
        use_lockfile = true
      }
    }
    ```

    `use_lockfile` turns on the lock. **Without it there's no lock.** The older way with a DynamoDB table is deprecated.

=== "Azure Storage"

    ```bash
    az storage account create --name <account> --resource-group <group> --sku Standard_ZRS \
      --allow-blob-public-access false --min-tls-version TLS1_2
    az storage account blob-service-properties update --account-name <account> --resource-group <group> \
      --enable-versioning true --enable-delete-retention true --delete-retention-days 30
    az storage container create --name tfstate --account-name <account> --auth-mode login
    ```

    In `backend.tf`:

    ```hcl
    terraform {
      backend "azurerm" {
        storage_account_name = "<account>"
        container_name       = "tfstate"
        key                  = "network-prod.tfstate"
        use_azuread_auth     = true
      }
    }
    ```

    The lock is built in. You need the role *Storage Blob Data Contributor* on the container.

## Log In

Terraform uses the login of your cloud tools. Never write keys in `.tf` files.

| Where | How |
|---|---|
| Your computer, AWS | `aws sso login`, then set `AWS_PROFILE` |
| Your computer, Azure | `az login`, then set `ARM_SUBSCRIPTION_ID` |
| vSphere | `VSPHERE_SERVER`, `VSPHERE_USER` and `VSPHERE_PASSWORD`, with a service account. Not `administrator@vsphere.local` |
| GitHub | [Without fixed keys](../security/authentication/index.md#github-without-fixed-keys) |

## Write Your First Project

A project is one folder:

| File | What's in it |
|---|---|
| `versions.tf` | Versions of Terraform and the providers |
| `backend.tf` | Where the state is |
| `main.tf` | What you want |
| `variables.tf`, `outputs.tf` | Inputs and results |
| `.terraform.lock.hcl` | Terraform writes it. **Commit it to Git** |

`versions.tf`:

```hcl
terraform {
  required_version = "~> 1.17"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.75"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}
```

`~> 6.75` allows 6.75 and later, but not 7.0. In December 2026 these are current: `hashicorp/aws` 6.75, `hashicorp/azurerm` 5.16, `vmware/vsphere` 2.18.

In `.gitignore`:

```text
.terraform/
*.tfstate
*.tfstate.*
*.tfplan
```

## Run It

```bash
terraform init
terraform fmt
terraform validate
terraform plan -out=change.tfplan
terraform apply change.tfplan
```

Read the plan before the last command. **Look for `destroy` and `must be replaced`.** Delete the plan file afterwards: it can hold passwords.

## Keep Production Separate

Give each environment its **own folder, its own state and its own login**. Put the shared part in a module:

```text
modules/network/        the shared code
envs/test/network/      small folder: backend, version, values
envs/prod/network/      the same, for production
```

Terraform also has *workspaces*. They keep several states for one folder. But all of them use the same storage and the same login. HashiCorp says they **aren't suitable** if environments need separate access. A forgotten `workspace select` is then enough to change production. Use them for short tests.

## Use GitHub

This plans each pull request. After the merge, it plans again, waits for a person, and applies **exactly the plan this person saw**.

```yaml
name: terraform
on:
  pull_request:
    paths: ['envs/prod/network/**']
  push:
    branches: [main]
    paths: ['envs/prod/network/**']

permissions:
  contents: read
  id-token: write

concurrency:
  group: network-prod
  cancel-in-progress: false

defaults:
  run:
    working-directory: envs/prod/network

jobs:
  plan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: hashicorp/setup-terraform@v4
        with:
          terraform_version: 1.17.3
      - uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: arn:aws:iam::<account_id>:role/<plan_role>
          aws-region: us-east-1
      - run: terraform init -input=false -lockfile=readonly
      - run: terraform plan -input=false -out=change.tfplan
      - if: github.event_name == 'push'
        uses: actions/upload-artifact@v7
        with:
          name: plan
          path: envs/prod/network/change.tfplan
          retention-days: 1

  apply:
    if: github.event_name == 'push'
    needs: plan
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: actions/checkout@v7
      - uses: hashicorp/setup-terraform@v4
        with:
          terraform_version: 1.17.3
      - uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: arn:aws:iam::<account_id>:role/<apply_role>
          aws-region: us-east-1
      - uses: actions/download-artifact@v8
        with:
          name: plan
          path: envs/prod/network
      - run: terraform init -input=false -lockfile=readonly
      - run: terraform apply -input=false change.tfplan
```

1. In GitHub, create the environment `production`, and add **required reviewers**. Without them, nobody is asked.
2. Create two roles: one that can only read, for the plan, and one that can change things. The plan role also needs to write the lock file.
3. Protect the `main` branch, so that every change needs a review.

!!! warning "Everyone who can read the repository can download the plan"
    A plan file can hold passwords in plain text. Use this only in a private repository, and [keep passwords out of the plan](../security/encryption/index.md#keep-passwords-out-of-the-state).

If something changed after the plan, Terraform says `Saved plan is stale` and does nothing. That's what you want. Run the workflow again.

## Look for Changes Outside Terraform

Run a check every day. See [Health checks](../operations/health-checks/index.md#check-for-drift-in-github).

## Verify

- `terraform plan` says `No changes`
- A second person, on another computer, gets the same answer
- While one person's plan is running, a second one waits or gets a lock error
- You can see older versions of the state in your storage

## See also

- [Procedures](../operations/procedures/index.md)
- [Authentication](../security/authentication/index.md)
- [Common issues](../troubleshooting/common-issues/index.md)
