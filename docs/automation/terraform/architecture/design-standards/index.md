---
tags:
  - architecture
  - terraform
description: "Terraform team standards: folders, names, versions, variables, tags, secrets and a review list."
---
# Terraform — Standards

<div class="kb-summary">
Rules that keep Terraform code easy to read and safe to change, for a team that shares it.

*Applies to: Terraform 1.11 and later (current: 1.17.3)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24

a: "Small project:\nown folder, own state"
b: "Fixed versions"
c: "No secrets in the code"
d: "A second person\nreads code and plan"
e: "The pipeline applies"
a -> b -> c -> d -> e
```

## Folders

Give each environment and each area its own folder and its own state. A mistake can then only reach a small part.

```text
modules/network/        the shared code
envs/test/network/      backend, versions, values
envs/prod/network/      the same, for production
```

| File | What's in it |
|---|---|
| `versions.tf` | Versions of Terraform and the providers |
| `backend.tf` | Where the state is |
| `main.tf` | What you want |
| `variables.tf`, `outputs.tf` | Inputs and results |
| `README.md` | What this is for, and who owns it |

[Keep production separate](../../deploy/index.md#keep-production-separate) explains why workspaces aren't enough.

## Names

| Thing | Rule | Example |
|---|---|---|
| Resource | Lower case with `_`. Don't repeat the type | `aws_vpc.main`, not `aws_vpc.main_vpc` |
| Variable | Says what it is, with the unit | `disk_size_gb` |
| Yes or no | Positive, so nobody has to think twice | `enable_backup`, not `disable_backup` |

## Fixed Versions

| Thing | Rule |
|---|---|
| Terraform | `required_version = "~> 1.17"` |
| Provider | `~>` with two numbers, plus the lock file in Git |
| Module from a registry | One exact version |
| Module from Git | A tag: `?ref=v2.0.0`. Never a branch |

```hcl
version = "~> 6.75"     # 6.75 and later, but not 7.0
version = "~> 6.75.0"   # only 6.75.x
version = "6.75.0"      # only this one
```

The lock file `.terraform.lock.hcl` keeps the versions of **providers**, not of modules. So modules need the exact number.

## Variables

Every variable has a type and a description. Check the value if only some values make sense:

```hcl
variable "environment" {
  type        = string
  description = "Which environment this is"

  validation {
    condition     = contains(["test", "prod"], var.environment)
    error_message = "Use test or prod."
  }
}
```

- **No default** for values that must be chosen, such as the environment
- Values without secrets go in `terraform.tfvars`. Terraform loads this file by itself, and also every file that ends in `.auto.tfvars`
- Another file needs `-var-file=<file>`. If you forget it, you get the default values. Separate folders avoid this

## Secrets

- `sensitive = true` only hides a value **on the screen**. It's still in the state and in a saved plan
- Don't make a password an output
- Keep it out of the state with [`ephemeral` and write-only arguments](../../security/encryption/index.md#keep-passwords-out-of-the-state)

Put this in `.gitignore`:

```text
.terraform/
*.tfstate
*.tfstate.*
*.tfplan
crash.log
```

## Tags

Set them once in the provider. AWS puts them on every resource that supports it:

```hcl
provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      environment = var.environment
      owner       = "platform-team"
      cost_centre = var.cost_centre
      managed_by  = "terraform"
      repo        = "platform-infra"
    }
  }
}
```

!!! note "Servers in an Auto Scaling group"
    `default_tags` doesn't reach them. Set the tags in the group, with `propagate_at_launch`.

## Review List

Before the merge, a second person checks:

- [ ] The plan is for the right environment
- [ ] Every `destroy` and `must be replaced` is wanted
- [ ] Databases and storage have `prevent_destroy`, and the protection of the cloud itself
- [ ] No password in the code, in a variable file or in an output
- [ ] No firewall rule open to `0.0.0.0/0` without a reason
- [ ] Storage is encrypted and not public
- [ ] Permissions are as small as possible. No `*` for actions and resources
- [ ] `.terraform.lock.hcl` is part of the change if a provider changed

Let the pipeline check the rest:

```bash
terraform fmt -check -recursive
terraform validate
trivy config .
```

[Trivy](https://trivy.dev/) looks for unsafe settings. It replaced the older tool `tfsec`.

## See also

- [Environment setup](../../deploy/index.md)
- [Procedures](../../operations/procedures/index.md)
- [Integrations](../integrations/index.md)
