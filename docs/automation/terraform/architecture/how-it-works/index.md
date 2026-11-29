---
tags:
  - architecture
  - terraform
description: "Terraform is a declarative infrastructure-as-code tool that manages resources across hundreds of providers via a consistent workflow. All execution is..."
---
# Terraform — How It Works

<div class="kb-summary">
Terraform is a declarative infrastructure-as-code tool that manages resources across hundreds of providers via a consistent workflow. All execution is driven by a single CLI binary — there are no separate agents.

*Applies to: Terraform CLI 1.x (checked against 1.17.2, released 2026-11-11)*
</div>

---

## High-Level Architecture

```d2
direction: right

DEV: "Developer / CI Pipeline" {shape: rectangle}
CLI: "Terraform CLI" {shape: rectangle}
PLAN: "terraform plan\nGenerate execution plan" {shape: rectangle}
APPLY: "terraform apply\nMutate infrastructure" {shape: rectangle}
INIT: "INIT" {shape: rectangle}
PR: "Provider Registry\nregistry.terraform.io" {shape: rectangle}
MR: "Module Registry\nprivate or public" {shape: rectangle}
STATE: "State Backend\nS3 / GCS / Azure Blob\n/ HCP Terraform" {shape: rectangle}
P1: "AWS Provider\nterraform-provider-aws" {shape: rectangle}
P2: "Azure Provider\nterraform-provider-azurerm" {shape: rectangle}
P3: "vSphere Provider\nterraform-provider-vsphere" {shape: rectangle}
P4: "Other Providers" {shape: rectangle}
AWS: "AWS APIs" {shape: rectangle}
AZ: "Azure ARM APIs" {shape: rectangle}
VS: "vSphere REST / SOAP APIs" {shape: rectangle}
OTHER: "Other Cloud/SaaS APIs" {shape: rectangle}
LOCK: "State Lock\nS3 lock file / Azure blob lease\n/ native backend lock" {shape: rectangle}

DEV -> CLI
CLI -> PLAN
CLI -> APPLY
INIT -> PR
INIT -> MR
PLAN -> STATE
APPLY -> STATE
PLAN -> P1
PLAN -> P2
PLAN -> P3
PLAN -> P4
P1 -> AWS
P2 -> AZ
P3 -> VS
P4 -> OTHER
STATE -> LOCK
```

---

## Module Registry

| Source | Example |
|---|---|
| Terraform Registry (public) | `source = "terraform-aws-modules/vpc/aws"` |
| Private registry | `source = "app.terraform.io/myorg/vpc/aws"` |
| Git | `source = "git::https://github.com/org/tf-modules.git//vpc?ref=v2.0.0"` |
| Local path | `source = "../modules/vpc"` |

```hcl
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "5.8.0"

  name = "prod-vpc"
  cidr = "10.0.0.0/16"

  azs             = ["eu-west-1a", "eu-west-1b", "eu-west-1c"]
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]

  enable_nat_gateway = true
  single_nat_gateway = false

  tags = local.common_tags
}
```

---

## Core Workflow

```bash
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=tfplan
terraform apply tfplan
terraform state list
terraform state show aws_vpc.main
terraform import aws_s3_bucket.assets my-existing-bucket-name
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/init, .../plan, .../apply and .../import (terraform fmt prints only the names of files it rewrote)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Backend initialization required: please run "terraform init"` | Run `terraform init` in the working directory before executing other terraform commands. |
    | `Error: resource aws_s3_bucket.assets does not exist in the state` | Ensure the resource identifier matches the actual AWS resource name and that the resource type is correct in your configuration. |
    | `Error: Error reading state file: stat .terraform/terraform.tfstate: no such file or directory` | Verify the working directory contains a valid Terraform configuration and run `terraform init` to initialize the backend. |
---

## See also

- [Terraform — Design Standards](../design-standards/)
- [Terraform — Integrations](../integrations/)
- [Terraform — Deploy](../../deploy/)
