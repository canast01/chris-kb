---
tags:
  - operations
  - terraform
description: "Check Terraform projects for changes made outside, stuck locks, old versions and missing state backups, with a daily drift check for GitHub."
---
# Terraform — Health Checks

<div class="kb-summary">
Find out if your real systems still match your code.

*Applies to: Terraform 1.17 (checked with 1.17.3). Most of it is true from 1.11 on*
</div>

```d2
direction: down
q: "Does the plan show changes?" {shape: diamond}
ok: "All good"
w: "Who changed it?" {shape: diamond}
c: "Put it into the code"
r: "Apply the code again"
q -> ok: "No"
q -> w: "Yes"
w -> c: "It should stay"
w -> r: "It was a mistake"
```

!!! note "What was checked"
    The facts come from [HashiCorp's Terraform documentation](https://developer.hashicorp.com/terraform), read in December 2026. The commands for state, plans and workspaces, and both scripts, were tested with Terraform 1.17.3 and small local examples. **Nothing was run against a real cloud or vCenter.**

## Before you begin

- **Access:** read access to the state and to the cloud
- **Changes:** these checks change nothing
- **Names:** replace anything in `<angle_brackets>` with your own value

## Run This Routine

In the folder of the project:

```bash
terraform version
terraform workspace show
terraform init -input=false -lockfile=readonly
terraform validate
terraform state list | wc -l
terraform plan -input=false -lock=false -detailed-exitcode; echo "Result: $?"
```

| Check | Good | If not |
|---|---|---|
| Version | The one your team uses | [Upgrade](../install-upgrade/index.md) |
| Workspace | The one you expect | Select the right one before you do anything |
| `init` | No error | If the lock file doesn't match, find out who changed a version |
| Number of objects | About the same as last time | A big drop: did someone remove objects, or is it the wrong project? |
| Result | `0` | `2`: something differs. `1`: read the error |

`-lock=false` is fine here, because this plan only reads. Never use it with `apply`.

## Something Differs

**Don't just apply.** The plan would undo what someone did, maybe during an incident last night.

1. Read which values differ.
2. Ask who changed them, or look in your cloud's log: CloudTrail in AWS, the activity log in Azure.
3. Decide:

| The change was | Do this |
|---|---|
| Right, and should stay | Put it into your code, until the plan shows `No changes` |
| A mistake | Apply your code, after a review |
| Made by the cloud itself, all the time | Leave this value to the cloud with `ignore_changes` |

```hcl
lifecycle {
  ignore_changes = [tags["LastBackup"]]
}
```

## Check for Drift in GitHub

```yaml
name: drift
on:
  schedule:
    - cron: '0 6 * * *'
  workflow_dispatch:

permissions:
  contents: read
  id-token: write

jobs:
  drift:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: hashicorp/setup-terraform@v4
        with:
          terraform_version: 1.17.3
          terraform_wrapper: false
      - uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: arn:aws:iam::<account_id>:role/<plan_role>
          aws-region: us-east-1
      - run: terraform -chdir=envs/prod/network init -input=false -lockfile=readonly
      - run: terraform -chdir=envs/prod/network plan -input=false -lock=false -detailed-exitcode
```

If something differs, the last step ends with 2, and the workflow fails. GitHub then tells you.

!!! warning "`terraform_wrapper: false` is important"
    Normally, `setup-terraform` puts a helper around the `terraform` command. This helper turns the result 2 into a success. **The check would stay green even if something differs.**

    Test it: change a tag by hand in a test environment, and look if the workflow turns red.

For many projects on one server, use the [drift script](../scripts/index.md#check-many-projects-for-drift).

## Once a Month

- **State backup:** are versions still on? See [Backup & Restore](../backup-restore/index.md)
- **Old locks:** is there a `.tflock` file that's older than a day? Find its owner. See [The state is locked](../../troubleshooting/common-issues/index.md#the-state-is-locked)
- **Versions:** are there new versions of Terraform and your providers? Read what they fix
- **Access:** who can read the state? Is it still right?
- **Size:** if a plan takes more than a few minutes, split the project

## Verify

- You ran the check for every project, and know the reason for each difference
- You tested that the daily check really turns red

## See also

- [Procedures](../procedures/index.md)
- [Common issues](../../troubleshooting/common-issues/index.md)
- [Scripts](../scripts/index.md)
