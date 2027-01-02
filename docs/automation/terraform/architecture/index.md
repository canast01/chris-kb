---
tags:
  - architecture
  - terraform
description: "How Terraform is built, and where to keep its state: AWS, Azure, Google Cloud or HCP Terraform."
---
# Terraform — Architecture

<div class="kb-summary">
How Terraform is built, and where to keep its state.

*Applies to: Terraform CLI 1.x (checked against 1.17.2, released 2026-11-11)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Code, state, real objects, and what each command does.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>AWS, vSphere, Vault, GitHub and more.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Folders, names, versions and a review list.</span></a>
<a class="kb-card" href="ports/"><strong>Ports</strong><span>What Terraform must reach.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
t: "Terraform"
s: "State:\nwhat it manages"
p: "Provider:\nknows one platform"
a: "AWS, Azure,\nvSphere ..."
t -> s: "reads, writes"
t -> p -> a
```


## Where to Keep the State

The state is Terraform's memory. In a team, keep it in one shared place that can be **locked**, so that two people can't change it at the same time.

| Place | How it locks |
|---|---|
| Amazon S3 | Set `use_lockfile = true`. The old way with DynamoDB is on its way out ([HashiCorp](https://developer.hashicorp.com/terraform/language/backend/s3)) |
| Azure Storage | By itself |
| Google Cloud Storage | By itself |
| HCP Terraform (by HashiCorp) | By itself |

Turn on versions in the storage, so that you can go back. The state can hold passwords, so few people should be able to read it.
