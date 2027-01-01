---
tags:
  - architecture
  - terraform
description: "How Terraform compares your code, its state and the real objects, and what providers and modules do."
---
# Terraform — How It Works

<div class="kb-summary">
Terraform compares what you want with what exists, shows the difference, and then makes the change.

*Applies to: Terraform 1.11 and later (current: 1.17.3)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24

c: "Your code:\nwhat you want"
s: "State:\nwhat Terraform manages"
r: "Real objects:\nwhat exists"
p: "plan:\nshows the difference"
a: "apply:\nchanges the real objects"
c -> p
s -> p
r -> p: "provider asks"
p -> a: "you agree"
```

After an apply, Terraform writes the new facts into the state.

## The Parts

| Part | What it does |
|---|---|
| **Terraform CLI** | One program. It runs on your computer or in a pipeline. There's nothing to install on the servers |
| **Provider** | A plugin that knows one platform, such as AWS, Azure or vSphere, and talks to its API |
| **State** | Terraform's list: which object in the code is which real object |
| **Backend** | Where the state is stored. Most can lock it, so that two people can't write at once |
| **Module** | A folder of code that you use more than once |

## What Each Command Does

| Command | What happens |
|---|---|
| `terraform init` | Downloads providers and modules, and connects to the state |
| `terraform plan` | Asks the platform what exists, and compares. Changes no real object |
| `terraform apply` | Makes the changes, in the right order, up to 10 at once |

Terraform finds the order by itself. If a server uses the ID of a network, the network comes first.

## Good to Know

- **Only what's in the state counts.** Terraform doesn't see objects that others made
- **It doesn't go back.** If an apply fails in the middle, what's done stays done
- **Some changes need a new object.** The plan then says `must be replaced`. The old object and its data are gone
- **The state can hold passwords** in plain text
- **Deleting code deletes the object** at the next apply

## Modules

```hcl
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "<version>"

  name = "prod"
  cidr = "10.0.0.0/16"
}
```

| Where it comes from | How `source` looks |
|---|---|
| Public registry | `terraform-aws-modules/vpc/aws` |
| Private registry | `app.terraform.io/<organization>/vpc/aws` |
| Git | `git::https://github.com/<org>/<repo>.git//vpc?ref=v2.0.0` |
| Your own folder | `../../modules/vpc` |

`version` only works with a registry. For Git, use `?ref=` with a tag. Read a public module before you use it: it runs with your rights.

## See also

- [Standards](../design-standards/index.md)
- [CLI reference](../../operations/cli-reference/index.md)
- [HashiCorp: the purpose of state](https://developer.hashicorp.com/terraform/language/state/purpose)
