---
tags:
  - security
  - terraform
description: "Decide who can read the Terraform state, who can plan and who can apply, with separate logins for each environment and small cloud roles."
---
# Terraform — Access Control

<div class="kb-summary">
Decide who can read the state, who can plan, and who can apply.

*Applies to: Terraform 1.17 (checked with 1.17.3). Most of it is true from 1.11 on*
</div>

```d2
direction: right
d: "Developer"
p: "Plan role:\nreads only"
r: "Reviewer"
a: "Apply role:\ncan change"
c: "Production"
d -> p: "Pull request"
p -> r: "Plan"
r -> a: "Approves"
a -> c
```

!!! note "What was checked"
    The facts come from [HashiCorp's Terraform documentation](https://developer.hashicorp.com/terraform), read in December 2026. The commands for state, plans and workspaces, and both scripts, were tested with Terraform 1.17.3 and small local examples. **Nothing was run against a real cloud or vCenter.**

## Before you begin

- **Access:** an administrator of your cloud and of your Git repository
- **Changes:** test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## Who Needs What?

| Who | State | Cloud |
|---|---|---|
| Developer | Nothing in production | Nothing in production |
| Plan role, in the pipeline | Read, and write the lock | Read |
| Apply role, in the pipeline | Read and write | Change, but only what this project manages |
| Emergency account | Read and write | Change. Every use raises an alert |

**Reading the state is a strong right.** The state can hold passwords in plain text. Treat it like a password store.

## The State in AWS

Give a role access to **one** state file, and not to the whole bucket:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::<bucket>"
    },
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": "arn:aws:s3:::<bucket>/network/prod.tfstate"
    },
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"],
      "Resource": "arn:aws:s3:::<bucket>/network/prod.tfstate.tflock"
    }
  ]
}
```

- For the plan role, remove `s3:PutObject` from the second part
- Nobody needs `s3:DeleteObject` on the state itself, and nobody needs `s3:DeleteObjectVersion`. So the old versions stay safe

## The State in Azure

Give the role *Storage Blob Data Contributor* on the **container**, and not on the subscription. Use one container per environment. Set `use_azuread_auth = true`, and turn off the account keys: anyone with a key can read everything.

## Separate the Environments

- Test and production have different accounts or subscriptions, different state storage and different roles
- *Workspaces* **don't** separate access. They all use the same storage and login. See [Keep Production Separate](../../deploy/index.md#keep-production-separate)

## Who Can Change the Code?

Someone who can merge code can change production. So:

- Protect the `main` branch. Every change needs a review by someone else
- Give a named team the last word on `envs/prod/` and `.github/`, with a `CODEOWNERS` file
- Let the environment `production` ask for an approval before the apply

!!! warning "A plan already runs code"
    In a pull request, someone can add a provider or a script that runs **during the plan**, with the plan role. So this role must only be able to read, and it must not see production passwords. Don't run plans for pull requests from strangers.

## Verify

- With the plan role, `terraform apply` fails with an access error
- A developer can't download the production state
- A change without a review can't reach `main`
- Your cloud's log shows who read the state

## See also

- [Authentication](../authentication/index.md)
- [Encryption](../encryption/index.md)
- [HashiCorp: the S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)
