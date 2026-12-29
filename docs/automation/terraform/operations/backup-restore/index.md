---
tags:
  - operations
  - terraform
description: "Protect the Terraform state with versions, go back to an older state safely, and recover if the state is lost."
---
# Terraform — Backup & Restore

<div class="kb-summary">
Protect your state, go back to an older one, and recover if it is lost.

*Applies to: Terraform 1.17 (checked with 1.17.3). Most of it is true from 1.11 on*
</div>

```d2
direction: down
q: "What is wrong?" {shape: diamond}
a: "Fix the .tf files\nand apply"
b: "Restore an older\nstate version"
c: "Import the\nobjects again"
q -> a: "A bad change"
q -> b: "The state is damaged"
q -> c: "The state is lost"
```

!!! note "What was checked"
    The facts come from [HashiCorp's Terraform documentation](https://developer.hashicorp.com/terraform), read in December 2026. The commands for state, plans and workspaces, and both scripts, were tested with Terraform 1.17.3 and small local examples. **Nothing was run against a real cloud or vCenter.**

## Before you begin

- **Access:** read and write access to the state storage
- **Changes:** tell your team, and stop all pipelines for this project. Nobody may run Terraform during a restore
- **Names:** replace anything in `<angle_brackets>` with your own value

## What the State Is, and Isn't

The state is Terraform's **list** of your objects. It isn't a backup of them. Restoring an old state brings back **no** server and **no** data. For these, you need normal backups.

If a change was bad, don't restore the state. Go back to the old code in Git, plan, and apply.

## Have a Backup All the Time

| Storage | Turn on |
|---|---|
| AWS S3 | Bucket versioning |
| Azure Storage | Blob versioning, and soft delete |
| HCP Terraform | Nothing. It keeps old versions |

Check it now:

```bash
aws s3api get-bucket-versioning --bucket <bucket>
aws s3api list-object-versions --bucket <bucket> --prefix <key> --max-items 5
```

Before a risky step, also save a copy:

```bash
umask 077
terraform state pull > before-change.tfstate
```

It can hold passwords. Don't put it in Git, and delete it later.

## Go Back to an Older State

Do this only if the state itself is damaged, for example after a wrong `terraform state rm`.

1. Stop all pipelines and tell your team.
2. Save the state that you have now, even if it's broken:

    ```bash
    terraform state pull > broken.tfstate
    ```

3. Find the right older version, and download it:

    ```bash
    aws s3api list-object-versions --bucket <bucket> --prefix <key>
    aws s3api get-object --bucket <bucket> --key <key> --version-id <version_id> old.tfstate
    ```

4. Look at both. `lineage` must be the same:

    ```bash
    jq '{serial, lineage, objects: (.resources | length)}' broken.tfstate old.tfstate
    ```

5. The old one has a lower `serial`, so Terraform refuses it. That's a safety check. Don't use `-force`. Give your copy the next number:

    ```bash
    new=$(( $(jq .serial broken.tfstate) + 1 ))
    jq --argjson n "$new" '.serial = $n' old.tfstate > restore.tfstate
    terraform state push restore.tfstate
    ```

6. Plan, and read it **very carefully**:

    ```bash
    terraform plan
    ```

    Objects that were made after this old version aren't in the list. Terraform wants to create them a second time. [Import](../procedures/index.md#take-over-an-existing-object) them first.

7. Apply only when the plan shows what you expect. Then start the pipelines again, and delete the copies.

## The State Is Lost

Your objects still run. Terraform just doesn't know them any more.

1. **Don't run `terraform apply`.** It would try to create everything again.
2. Look for a copy: old versions in the storage, a colleague's `terraform.tfstate.backup`, or a pipeline.
3. If there's none, import every object. Start with the most important ones. See [Take Over an Existing Object](../procedures/index.md#take-over-an-existing-object).

## Practise It

Once a year, in a test project:

1. Create two small objects.
2. Remove one from the state with `terraform state rm`.
3. Restore the older version with the steps above.
4. `terraform plan` must say `No changes`.

## Verify

- `terraform plan` says `No changes`, or only shows what you expect
- `terraform state list` shows all your objects
- The pipelines run again

## See also

- [Procedures](../procedures/index.md)
- [Health checks](../health-checks/index.md)
- [HashiCorp: recover state](https://developer.hashicorp.com/terraform/cli/state/recover)
