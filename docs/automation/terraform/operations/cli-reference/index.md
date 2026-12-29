---
tags:
  - operations
  - terraform
description: "Terraform commands for daily work: plan, apply, state, import, workspaces and debugging, with the risky ones marked."
---
# Terraform CLI Reference

<div class="kb-summary">
The Terraform commands you need, and which ones are risky.

*Applies to: Terraform 1.17 (checked with 1.17.3). Most of it is true from 1.11 on*
</div>

```d2
direction: right
i: "init"
v: "validate"
p: "plan"
a: "apply"
i -> v -> p -> a
```

!!! note "What was checked"
    The facts come from [HashiCorp's Terraform documentation](https://developer.hashicorp.com/terraform), read in December 2026. The commands for state, plans and workspaces, and both scripts, were tested with Terraform 1.17.3 and small local examples. **Nothing was run against a real cloud or vCenter.**

## Before you begin

- **Access:** the login for your cloud, and read access to the state. Applying needs more rights
- **Changes:** the tables say which commands change something
- **Names:** replace anything in `<angle_brackets>` with your own value

## Every Day

| Command | What it does | Changes something? |
|---|---|---|
| `terraform init` | Downloads providers and modules, and connects to the state | Only your folder |
| `terraform fmt -recursive` | Makes your files look the same | Your files |
| `terraform validate` | Finds mistakes in the files | No |
| `terraform plan -out=x.tfplan` | Shows and saves what would change | No |
| `terraform show x.tfplan` | Shows a saved plan | No |
| `terraform apply x.tfplan` | Does what the saved plan says, **without asking** | **Yes** |
| `terraform apply` | Makes a new plan, and asks you | **Yes** |
| `terraform destroy` | Deletes **everything** in this project | **Yes** |

### Read a Plan

| Sign | Means |
|---|---|
| `+` | Create |
| `~` | Change it, and keep it |
| `-` | Delete |
| `-/+` | **Delete it, then create a new one.** The data on it is gone |
| `+/-` | Create the new one first, then delete the old one |

List what a saved plan would delete:

```bash
terraform show -json x.tfplan |
  jq -r '.resource_changes[] | select(.change.actions | index("delete")) | .address'
```

## Useful Options

| Option | Use |
|---|---|
| `-var-file=prod.tfvars` | Take values from a file |
| `-refresh-only` | Take changes that were made outside into the state. It changes no object |
| `-replace=<address>` | Make this one object new |
| `-detailed-exitcode` | 0 = no changes, 1 = error, 2 = changes |
| `-parallelism=5` | Do fewer things at once. The default is 10 |
| `-input=false` | Never wait for an answer. For pipelines |
| `-lockfile=readonly` | For `init`: use exactly the provider versions in the lock file |

Avoid these:

| Option | Why |
|---|---|
| `-target=<address>` | It skips the rest. HashiCorp says it's for exceptional cases only |
| `-auto-approve` without a saved plan | Nobody has seen what it does |
| `-lock=false` with `apply` | Two people can damage the state |
| `-refresh=false` | The plan may be wrong |

## State

These only read:

```bash
terraform state list
terraform state show '<address>'
terraform output
terraform output -raw <name>
```

`-raw` and `-json` also show values that are marked as sensitive.

Write addresses with `["name"]` in single quotes: `'aws_instance.web["a"]'`.

These change the list, but not the objects. In a team, use the **block** in your code. Then the plan shows it first, and others can review it.

| Task | Command | Better: a block |
|---|---|---|
| Rename | `terraform state mv` | [`moved`](../procedures/index.md#rename-or-move-an-object) |
| Stop managing an object | `terraform state rm` | [`removed`](../procedures/index.md#stop-managing-an-object) |
| Take over an object | `terraform import` | [`import`](../procedures/index.md#take-over-an-existing-object) |

These are for emergencies:

| Command | Read first |
|---|---|
| `terraform state push` | [Go back to an older state](../backup-restore/index.md#go-back-to-an-older-state) |
| `terraform force-unlock` | [The state is locked](../../troubleshooting/common-issues/index.md#the-state-is-locked) |

## Workspaces

```bash
terraform workspace show
terraform workspace list
terraform workspace new <name>
terraform workspace select <name>
```

They're for short tests, and not to [separate production](../../deploy/index.md#keep-production-separate).

## Try and Debug

```bash
terraform console
terraform providers
TF_LOG=DEBUG TF_LOG_PATH=debug.log terraform plan
```

- In `console`, type an expression, such as `length(var.names)`, and see its value
- The debug log can hold passwords and tokens. Delete it afterwards

## See also

- [Procedures](../procedures/index.md)
- [Scripts](../scripts/index.md)
- [HashiCorp: all commands](https://developer.hashicorp.com/terraform/cli/commands)
