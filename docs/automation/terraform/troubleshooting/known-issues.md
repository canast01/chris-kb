---
tags:
  - troubleshooting
  - terraform
  - automation
  - known-issues
description: "Terraform error messages with cause and safe fix: state and locking, init and backend, providers, limits, HCP Terraform, and OpenTofu differences."
---
# Terraform / OpenTofu — Known Issues and Error Codes

<div class="kb-summary">
Look up an error message, and find its cause and a safe fix.

*Applies to: Terraform 1.17 (checked with 1.17.3). Most of it is true from 1.11 on*
</div>

```d2
direction: down
m: "Error message"
s: "State"
i: "Init and versions"
p: "Provider"
h: "HCP Terraform"
m -> s
m -> i
m -> p
m -> h
```

!!! note "What was checked"
    The facts come from [HashiCorp's Terraform documentation](https://developer.hashicorp.com/terraform), read in December 2026. The commands for state, plans and workspaces, and both scripts, were tested with Terraform 1.17.3 and small local examples. **Nothing was run against a real cloud or vCenter.**

## Before you begin

- **Access:** read access to the project
- **Changes:** looking is safe. Save a copy of the state before you change it
- **Names:** replace anything in `<angle_brackets>` with your own value

## State

| Message | Cause | Fix |
|---|---|---|
| `Error acquiring the state lock` | Someone else is working, or a run died | [First ask who](common-issues/index.md#the-state-is-locked) |
| `Saved plan is stale` | The state changed after you planned | Plan again, and read it again |
| `cannot import state with serial X over newer state with serial Y` | You're pushing an older state | Usually it saved you. See [how to go back](../operations/backup-restore/index.md#go-back-to-an-older-state) |
| `state snapshot was created by Terraform vX, which is newer than current` | Someone used a newer version | Use the same version or a newer one |
| `Instance cannot be destroyed` | `prevent_destroy` works | Is the deletion really what you want? |

## Init and Versions

| Message | Cause | Fix |
|---|---|---|
| `Backend initialization required` | The `backend` block changed | `terraform init -migrate-state` to take the state with you. `-reconfigure` leaves it behind |
| `Inconsistent dependency lock file` | A version changed, but the lock file didn't | `terraform init`, then commit the lock file |
| `doesn't match any of the checksums previously recorded` | Another system, or a changed file | [Add the checksums](../operations/install-upgrade/index.md#upgrade-a-provider) for this system. If the system is the same, **stop and find out why** |
| `Unsupported Terraform Core version` | The project needs another version | Install that version. Don't just change the number |
| `Failed to query available provider packages` | No way to `registry.terraform.io`, or no version fits | Check the proxy and your version rules |

## Providers

| Message | Cause | Fix |
|---|---|---|
| `Provider produced inconsistent result after apply` | A bug in the provider, or the cloud was slow | Plan again. If it stays, look in the provider's issues on GitHub |
| `Provider produced inconsistent final plan` | A bug in the provider | Update the provider, or report it |
| `429`, `Throttling`, `Too Many Requests` | Too many calls | `-parallelism=5`, and split the project |
| `timeout while waiting for state to become ...` | The cloud needs longer | Look at the object in the console. Raise the `timeouts` if the provider has them |
| `x509: certificate signed by unknown authority` | An unknown CA, often a proxy or vCenter | Add your company's CA to your computer. Don't skip the check |

## HCP Terraform and Terraform Enterprise

| What you see | Look at |
|---|---|
| A run waits for a long time | Is another run in this workspace waiting for an approval? Is an agent free? |
| An agent isn't connected | Port 443 from the agent to the server, and its token |
| `terraform login` works, but the cloud login doesn't | They're separate. The cloud login belongs in the workspace, best with *dynamic provider credentials* |

## OpenTofu

OpenTofu is a free project that started from Terraform 1.5. It uses the command `tofu`.

- Both have changed since then. New features in one often don't exist in the other
- OpenTofu can encrypt the state itself. Terraform can't read such a state
- Don't use both for the same project. Before you switch, read the [migration guide](https://opentofu.org/docs/intro/migration/) for your version, and save a copy of the state

## Not in the List?

```bash
TF_LOG=DEBUG TF_LOG_PATH=debug.log terraform plan
```

Read the last lines before the error. The log can hold passwords, so never post it. Then search the issues of [Terraform](https://github.com/hashicorp/terraform/issues) or of the provider.

## See also

- [Common issues](common-issues/index.md)
- [Diagnostics](diagnostics/index.md)
- [GitHub Actions: known issues](../../github-actions/troubleshooting/known-issues.md)
