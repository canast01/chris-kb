---
tags:
  - troubleshooting
  - terraform
description: "Who to ask about a Terraform problem, what to collect without sharing secrets, and what not to do."
---
# Terraform — Escalation

<div class="kb-summary">
Find the right place to ask, and collect what they need without sharing secrets.

*Applies to: Terraform 1.11 and later, HCP Terraform and Terraform Enterprise*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24

q1: "HCP Terraform\nor Enterprise?" {shape: diamond}
q2: "The platform\nsays no?" {shape: diamond}
q3: "The message names\na resource?" {shape: diamond}
h: "HashiCorp\nsupport"
v: "Cloud or VMware\nsupport"
p: "The provider,\non GitHub"
c: "Terraform,\non GitHub"
q1 -> h: "Yes"
q1 -> q2: "No"
q2 -> v: "Yes"
q2 -> q3: "No"
q3 -> p: "Yes"
q3 -> c: "No"
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- **Stop first.** Don't run `terraform apply` again to see if it helps. Stop the pipelines for this project too
- **Save the state:** `umask 077`, then `terraform state pull > before.tfstate`. It can hold passwords, so it's only for you
- **Look here first:** [Known issues](../known-issues.md) and [Common issues](../common-issues/index.md)

## Who to Ask

| What you see | Ask |
|---|---|
| The message names a resource, or says `Provider produced ...` | The provider's project on GitHub |
| `Terraform crashed`, with a stack trace | Read the first lines: they say if it was a provider or Terraform |
| `AccessDenied`, a quota or a limit | Your cloud team, or the support of the platform |
| Runs, workspaces or policies in HCP Terraform | [HashiCorp support](https://support.hashicorp.com/). First look at the [status page](https://status.hashicorp.com/) |
| A question about how to do something | The [community forum](https://discuss.hashicorp.com/) |

Support needs a paid plan. GitHub and the forum have no promised answer time. If production is down, work with your platform's support and your own team at the same time.

## Collect the Facts

```bash
terraform version
terraform providers
terraform workspace show
terraform state list | wc -l
```

Then write down:

```text
What fails:         the exact message, from the first line
Since when:         date and time, with the time zone
Last good apply:    date and time
What changed:       code, provider version, rights, the platform
What is affected:   which service, how many users
State of the apply: not started, or stopped in the middle (which objects are done)
Already tried:      what, and what happened
```

A debug log helps for provider faults. See [how to make one](../diagnostics/index.md#6-debug-log). **Read it before you share it.**

## Report a Provider Fault

1. Search the open and closed issues of the provider. Is your message there? Add your versions, not just "me too".
2. Test with the newest version of the provider, in a test project.
3. Make the smallest example that shows the fault. Use made-up names, and no real addresses or account numbers.
4. Open a new issue, and fill in the form: versions, example, what you expected, what happened.

!!! danger "GitHub issues are public"
    Everyone can read them, also after you delete a text. Never paste a state, a plan or a full log.

    **Did you find a security hole?** Don't open an issue. Use the address on [HashiCorp's security page](https://www.hashicorp.com/trust/security).

## Don't Do This

| Don't | Why | Do this |
|---|---|---|
| Edit the state in a text editor | One mistake, and Terraform can't read it | [Go back to an older one](../../operations/backup-restore/index.md#go-back-to-an-older-state) |
| Use `force-unlock` to get on | Two runs can write at once | [Ask first who holds the lock](../common-issues/index.md#the-state-is-locked) |
| Clean up with `destroy -target` | It can also delete things that depend on it | Plan, and read it |
| Send the state file | It can hold passwords | `terraform state list` shows names only |

## No Progress?

- Ask for the next step, and for a time
- Say clearly what's down, and what it costs you
- In a paid case, ask to raise the severity or to speak with a manager
- Work on a way around it: go back in Git, or make the change by hand and [import it](../../operations/procedures/index.md#take-over-an-existing-object) later

## Verify resolution

- `terraform plan` says `No changes`, or only what you expect
- Nobody holds the lock, and the pipelines run again
- The copies of the state and the log are deleted
- You wrote down the cause, and what helped

## See also

- [Diagnostics](../diagnostics/index.md)
- [Common issues](../common-issues/index.md)
- [Backup & Restore](../../operations/backup-restore/index.md)
