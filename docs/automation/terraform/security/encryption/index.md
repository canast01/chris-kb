---
tags:
  - security
  - terraform
description: "Keep passwords out of the Terraform state and plan with ephemeral values and write-only arguments, and encrypt the state in your storage."
---
# Terraform — Encryption

<div class="kb-summary">
Keep passwords out of your state, and encrypt what is left.

*Applies to: Terraform 1.17 (checked with 1.17.3). Most of it is true from 1.11 on*
</div>

```d2
direction: right
v: "Secrets manager"
t: "Terraform run"
d: "Database"
s: "State file"
v -> t: "Password"
t -> d: "Password"
t -> s: "No password"
```

!!! note "What was checked"
    The facts come from [HashiCorp's Terraform documentation](https://developer.hashicorp.com/terraform), read in December 2026. The commands for state, plans and workspaces, and both scripts, were tested with Terraform 1.17.3 and small local examples. **Nothing was run against a real cloud or vCenter.**

## Before you begin

- **Access:** write access to the project. For changes to the storage, a cloud administrator
- **Changes:** test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## `sensitive` Doesn't Encrypt

```hcl
variable "db_password" {
  type      = string
  sensitive = true
}
```

This only hides the value **on the screen**. It's still in plain text in:

- the state file
- a saved plan file
- the output of `terraform show -json` and `terraform output -json`

## Keep Passwords Out of the State

With `ephemeral`, Terraform uses a value during the run, and stores it nowhere. This needs Terraform 1.11, and a resource with a *write-only* argument. Its name often ends in `_wo`.

This example reads a password from AWS Secrets Manager, and gives it to a database:

```hcl
ephemeral "aws_secretsmanager_secret_version" "db" {
  secret_id = "<secret_name>"
}

resource "aws_db_instance" "main" {
  # ...
  username            = "app"
  password_wo         = ephemeral.aws_secretsmanager_secret_version.db.secret_string
  password_wo_version = 1
}
```

Terraform doesn't store the password, so it can't see when it changes. **To send a new password, raise the number** in `password_wo_version`.

Even better: let the cloud do it. For a database in AWS, `manage_master_user_password = true` creates the password and changes it regularly. Terraform never sees it.

### What If the Resource Can't Do This?

Then the value ends up in the state. Common examples are `random_password`, `tls_private_key`, and a normal `data` block that reads a secret. If you can't avoid them, protect the state as well as the secret itself.

### A Password Is Already in the State

1. Change the code to a write-only argument, and apply.
2. **Change the password.** Older versions of the state still hold the old one.
3. Check that it's gone:

    ```bash
    terraform state pull | grep -c '<part_of_the_old_password>'
    ```

    It must say `0`. Start the line with a space, so that many shells don't save it in the history.

## Encrypt the Storage

=== "AWS S3"

    S3 encrypts new files by itself. With your own key, you also decide who can decrypt them, and see each use in the log:

    ```hcl
    backend "s3" {
      # ...
      encrypt    = true
      kms_key_id = "arn:aws:kms:<region>:<account_id>:key/<key_id>"
    }
    ```

    The role needs `kms:Encrypt`, `kms:Decrypt` and `kms:GenerateDataKey`.

=== "Azure Storage"

    Azure always encrypts it. You can use your own key from Key Vault for the storage account.

=== "On your computer"

    **Nothing is encrypted.** Use local state only for tests, and encrypt your disk.

If you lose your own key, you lose the state. Turn on the protection against deletion for the key.

## Files That Need Care

| File | Can hold passwords? | Do this |
|---|---|---|
| `*.tfstate`, and copies of it | Yes | Never in Git. Delete copies |
| `*.tfplan` | Yes | Delete it after the apply |
| `*.tfvars` | If you put them there | Don't |
| Debug logs from `TF_LOG` | Yes | Delete them |
| `.terraform.lock.hcl` | No | Commit it to Git |

## Verify

- Search the state for a known test password. It isn't there
- Someone without access to the key can't open the state file
- `git log --all --oneline -- '*.tfstate' '*.tfplan'` shows nothing

## See also

- [Access control](../access-control/index.md)
- [HashiCorp: sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)
- [HashiCorp: write-only arguments](https://developer.hashicorp.com/terraform/language/manage-sensitive-data/write-only)
