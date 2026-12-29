---
tags:
  - operations
  - terraform
description: "Make a Terraform change safely, rename, import or release objects, replace one object, protect important ones, move the state, and delete a project."
---
# Terraform — Procedures

<div class="kb-summary">
Make a change safely, and take over, rename or release objects.

*Applies to: Terraform 1.17 (checked with 1.17.3). Most of it is true from 1.11 on*
</div>

```d2
direction: right
a: "Branch"
b: "Plan"
c: "Review"
d: "Apply the\nsaved plan"
e: "Plan again:\nno changes"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from [HashiCorp's Terraform documentation](https://developer.hashicorp.com/terraform), read in December 2026. The commands for state, plans and workspaces, and both scripts, were tested with Terraform 1.17.3 and small local examples. **Nothing was run against a real cloud or vCenter.**

## Before you begin

- **Access:** write access to the state, and the rights for the change
- **Changes:** test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## Make a Change

1. Get the newest code, and check that the plan shows `No changes`. If it doesn't, [solve that first](../health-checks/index.md#something-differs).
2. Change the code in a branch. Then:

    ```bash
    terraform fmt -recursive
    terraform validate
    terraform plan -out=change.tfplan
    ```

3. Let a second person read the code **and** the plan. Check:

    - Is anything deleted or replaced? (`-` or `-/+`)
    - Is the number of changes what you expect?
    - Is it the right environment?

4. For databases and disks, make a backup first. Terraform doesn't.
5. Apply the plan that you reviewed:

    ```bash
    terraform apply change.tfplan
    ```

    It doesn't ask again. If the state has changed since, it says `Saved plan is stale` and does nothing.

6. Run `terraform plan` again. It must show `No changes`.
7. Test the service itself. Delete the plan file.

**If the apply fails in the middle,** what's done stays done. Terraform doesn't go back. Read the error, fix it, and plan again.

**To go back,** undo the change in Git, plan and apply. This doesn't bring back deleted data.

## Rename or Move an Object

If you only rename it in the code, Terraform deletes the old one and creates a new one. Tell it that it's the same:

```hcl
moved {
  from = aws_instance.old_name
  to   = aws_instance.new_name
}
```

The plan must say `has moved to`, and nothing about `destroy`. Leave the block in the code until every environment has it.

## Take Over an Existing Object

Someone made it by hand, and you want to manage it with Terraform:

1. Add an `import` block. How the ID looks is in the provider's documentation:

    ```hcl
    import {
      to = aws_s3_bucket.logs
      id = "<bucket_name>"
    }
    ```

2. Let Terraform write a first version of the code:

    ```bash
    terraform plan -generate-config-out=generated.tf
    ```

    HashiCorp calls this option experimental. Clean the file up, and move the code to the right place.

3. Plan until it says `1 to import, 0 to add, 0 to change, 0 to destroy`. **If it wants to change or replace something, your code doesn't match yet.** Fix the code, and don't apply.
4. Apply. You can keep the `import` block as a note.

## Stop Managing an Object

The object should stay, but Terraform should forget it. Replace its `resource` block with:

```hcl
removed {
  from = aws_instance.web
  lifecycle {
    destroy = false
  }
}
```

The plan must say `will no longer be managed by Terraform`. **With `destroy = true`, it would be deleted.**

## Make One Object New

For example, a broken server:

```bash
terraform plan -replace='aws_instance.web["a"]' -out=change.tfplan
```

Read the plan. What's on the server is lost. Then apply.

## Protect Important Objects

```hcl
resource "aws_db_instance" "main" {
  # ...
  deletion_protection = true
  lifecycle {
    prevent_destroy = true
  }
}
```

- With `prevent_destroy`, a plan that would delete it stops with an error
- **It doesn't help if someone removes the whole block from the code.** So also turn on the protection of the cloud itself, here `deletion_protection`

## Move the State to Another Place

1. Stop all pipelines, and save a copy: `terraform state pull > before-move.tfstate`
2. Change the `backend` block.
3. Copy the state to the new place:

    ```bash
    terraform init -migrate-state
    ```

    Don't use `-reconfigure` here. It ignores the old place, and you start with an **empty** state.

4. Run `terraform state list` and `terraform plan`. All objects must be there, with `No changes`.
5. Tell your team to run `terraform init` too. Later, delete the old state and your copy.

## Delete a Whole Project

```bash
terraform workspace show
terraform plan -destroy -out=destroy.tfplan
terraform show destroy.tfplan
```

Read every line. Let a second person confirm the environment. Make backups of the data that you still need. Then:

```bash
terraform apply destroy.tfplan
```

## Verify

- `terraform plan` says `No changes`
- The service works, and you tested it yourself
- The code is merged, so the next person doesn't undo your change
- No plan file and no copy of the state is left on your computer

## See also

- [CLI reference](../cli-reference/index.md)
- [Backup & Restore](../backup-restore/index.md)
- [Common issues](../../troubleshooting/common-issues/index.md)
