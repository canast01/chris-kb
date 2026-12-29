---
tags:
  - security
  - terraform
description: "Make Terraform safer: fixed versions, checks before each apply, trusted modules, protection against deletion, and a pipeline nobody can go around."
---
# Terraform — Hardening

<div class="kb-summary">
Make it hard to break something, by mistake or on purpose.

*Applies to: Terraform 1.17 (checked with 1.17.3). Most of it is true from 1.11 on*
</div>

```d2
direction: down
a: "Fix all versions"
b: "Check the code by machine"
c: "Review the plan"
d: "Protect what must not be deleted"
e: "Watch for changes outside"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from [HashiCorp's Terraform documentation](https://developer.hashicorp.com/terraform), read in December 2026. The commands for state, plans and workspaces, and both scripts, were tested with Terraform 1.17.3 and small local examples. **Nothing was run against a real cloud or vCenter.**

## Before you begin

- **Access:** write access to the project and its pipeline
- **Changes:** test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## Fix All Versions

A provider is a program that runs with your cloud login. So decide which version runs.

| What | How |
|---|---|
| Terraform | `required_version`, and the same version in the pipeline |
| Providers | `required_providers`, and **commit `.terraform.lock.hcl`** |
| Modules from the Registry | `version = "5.1.2"`, an exact number |
| Modules from Git | `?ref=<commit>` in the address |
| GitHub actions | The full commit number is safest. A tag can be moved |

In the pipeline, always use:

```bash
terraform init -input=false -lockfile=readonly
```

It stops if a provider doesn't match the lock file.

**The lock file doesn't cover modules.** That's why modules need an exact version.

## Use Only Sources You Trust

- Look at who made a provider or module. `hashicorp/aws` is official. A similar name may not be
- Read a module before you use it. Copy important ones into your own registry
- Be careful with `local-exec`, `remote-exec` and `data "external"`: they run any program

## Check the Code by Machine

Run these for every pull request:

```bash
terraform fmt -check -recursive
terraform validate
trivy config .
```

`trivy` finds common mistakes, such as a public bucket or an open firewall rule. It comes after `tfsec`, which gets no new features. `checkov` is another good choice.

Start by reading the results. When the list is clean, let serious findings stop the merge.

For your own rules, such as "every object needs an owner tag", use Open Policy Agent with [Conftest](https://www.conftest.dev/), or the policies of HCP Terraform.

## Protect What Must Not Be Deleted

Use several of these for databases, storage and networks:

1. The protection of the cloud, such as `deletion_protection` in AWS or a lock in Azure
2. `prevent_destroy` in the code. It [doesn't help](../../operations/procedures/index.md#protect-important-objects) if someone removes the whole block
3. An apply role that isn't allowed to delete them
4. A limit for deletions, as in the [change script](../../operations/scripts/index.md#change-one-project-safely)

## Only the Pipeline Changes Production

- People have no write access to production, except in an emergency
- One run at a time, with `concurrency` in GitHub and a lock on the state
- Someone approves each apply, and it uses the plan that they saw
- A [daily check](../../operations/health-checks/index.md#check-for-drift-in-github) finds changes made by hand

## Keep Projects Small

A mistake can only break what's in the same state. So split by team, by environment, and by how often something changes. Networks and databases don't belong in the same project as an app that changes every day.

## Verify

- Change one checksum in the lock file in a test branch. The pipeline must stop
- Open a test pull request with a public bucket. The check must find it
- Nobody can apply from their own computer to production

## See also

- [Access control](../access-control/index.md)
- [Encryption](../encryption/index.md)
- [HashiCorp: the lock file](https://developer.hashicorp.com/terraform/language/files/dependency-lock)
