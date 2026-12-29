---
tags:
  - terraform
  - troubleshooting
search:
  boost: 1.5
description: "Fix common Terraform problems: a locked state, a plan that wants to delete too much, login errors, objects that already exist, and failed applies."
---
# Terraform — Common Issues

<div class="kb-summary">
Find your problem, and fix it without damaging the state.

*Applies to: Terraform 1.17 (checked with 1.17.3). Most of it is true from 1.11 on*
</div>

```d2
direction: down
q1: "Which step fails?" {shape: diamond}
i: "init: network, login\nor versions"
p: "plan: code, login\nor lock"
a: "apply: rights, limits\nor the cloud itself"
q1 -> i
q1 -> p
q1 -> a
```

!!! note "What was checked"
    The facts come from [HashiCorp's Terraform documentation](https://developer.hashicorp.com/terraform), read in December 2026. The commands for state, plans and workspaces, and both scripts, were tested with Terraform 1.17.3 and small local examples. **Nothing was run against a real cloud or vCenter.**

## Before you begin

- **Access:** read access to the state and to the cloud
- **Changes:** looking is safe. Before you change the state, [save a copy](../../operations/backup-restore/index.md#have-a-backup-all-the-time)
- **Names:** replace anything in `<angle_brackets>` with your own value

!!! danger "When you're not sure, don't apply"
    `plan` changes nothing. `apply`, `state rm`, `state push` and `force-unlock` do. Ask a second person first.

## The State Is Locked

`Error acquiring the state lock`

Someone else is probably working right now. Look at the message:

| Line | Tells you |
|---|---|
| `Who` | The person or the pipeline |
| `Created` | Since when, in UTC |
| `Operation` | What they're doing |

1. Ask this person, or look at this pipeline run. **Is it still running? Then wait.**
2. For a pipeline, you can let it wait by itself: `terraform plan -lock-timeout=10m`
3. Only if you're **sure** that the run is dead, use the ID from the message:

    ```bash
    terraform force-unlock <lock_id>
    ```

4. Then run `terraform plan`. The dead run may have done half of its work.

If you unlock while someone is still working, two runs write the state at the same time, and can destroy it.

## The Plan Wants to Delete or Replace Too Much

**Stop.** Then look for the cause:

| Cause | Check |
|---|---|
| Wrong environment | `terraform workspace show`, the `backend` block, and your cloud account |
| Old code | `git pull` |
| You renamed something | Add a [`moved` block](../../operations/procedures/index.md#rename-or-move-an-object) |
| You changed `count` to `for_each`, or removed one from the middle of a list | Every address changes. Add `moved` blocks |
| A value that can't be changed later | The plan says `# forces replacement` next to it |
| A new provider version | Read its upgrade guide |

## The Plan Wants to Create Everything Again

The state is empty, or it's the wrong one. **Don't apply.**

- Is it the right workspace and the right `key` in the `backend` block?
- Did someone run `init -reconfigure`? That starts with an empty state. Set the old `backend` block again
- Otherwise see [Backup & Restore](../../operations/backup-restore/index.md#the-state-is-lost)

## It Already Exists

`already exists`, `BucketAlreadyOwnedByYou` or similar, during an apply.

The object is there, but not in your state. **Don't delete it.** Find out who made it:

- It belongs to this project: [import it](../../operations/procedures/index.md#take-over-an-existing-object)
- It belongs to someone else: use another name

## Login Errors

| Message | Look at |
|---|---|
| `No valid credential sources found` | AWS doesn't find a login. Is `AWS_PROFILE` set? |
| `ExpiredToken` | Log in again |
| `AccessDenied`, `AuthorizationFailed` | The login works, but a right is missing. The message names it |

Who am I? `aws sts get-caller-identity` or `az account show`.

The state storage and the provider have **separate** logins. If `init` works and `plan` doesn't, or the other way round, that's why.

## The Apply Failed in the Middle

What's done stays done, and is in the state.

1. Read the **first** error. The others often follow from it.
2. Fix the cause: a missing right, a limit, a name.
3. Plan again. Terraform does only what's left.

An object that was only half made is marked as *tainted*. The next plan replaces it. If it's fine, use `terraform untaint '<address>'`.

## Problems in the Code

| Message | Fix |
|---|---|
| `Cycle` | Two objects need each other. Take the shared part out into its own resource. More `depends_on` makes it worse |
| `Invalid for_each argument ... cannot be determined until apply` | Use keys that you know before, such as names, and not IDs |
| `Reference to undeclared resource` | A spelling mistake, or it's in another module. Then use an `output` |
| `Unsupported argument` | The provider version doesn't know it. Compare the documentation for **your** version |
| `Provider configuration not present` | You removed a provider that the state still needs. Put it back, remove its objects first |

## It's Slow

- Split the project. That's the real fix
- For a quick look, `terraform plan -minimal-refresh` asks the cloud only about objects that you change. It can miss changes from outside, so don't use this for the final plan
- A higher `-parallelism` often makes it worse: the cloud then limits you

## Verify

- `terraform plan` shows `No changes`, or only what you expect
- You know the cause, and not only that the message is gone

## See also

- [Known issues](../known-issues.md)
- [Diagnostics](../diagnostics/index.md)
- [Backup & Restore](../../operations/backup-restore/index.md)
