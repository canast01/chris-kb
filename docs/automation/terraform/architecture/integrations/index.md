---
tags:
  - architecture
  - terraform
description: "Connect Terraform to AWS, Google Cloud, vSphere, Vault, GitHub, GitLab, Atlantis and HCP Terraform, and keep secrets out of the state."
---
# Terraform — Integrations

<div class="kb-summary">
Connect Terraform to clouds, vSphere, Vault and pipelines, and keep secrets safe.

*Applies to: Terraform 1.11 or later, provider versions checked in December 2026*
</div>

```d2
direction: down

p: "Pull request"
n: "terraform plan"
r: "A person\nreads the plan"
m: "Merge to main"
a: "terraform apply"
s: "State file:\nstored safely, locked"

p -> n
n -> r
r -> m: approved
m -> a
a -> s: writes
n -> s: reads
```

## Rules for every connection

- **No passwords or keys in `.tf` files**
- **The state file and a saved plan can hold secrets [in clear text](https://developer.hashicorp.com/terraform/cli/commands/plan)**, also if the screen shows `(sensitive value)`. Limit who can read them. Never put them in Git
- Commit the file `.terraform.lock.hcl`, so everyone uses the same provider versions
- Read the plan before you apply. Look for `destroy` and `must be replaced`

## AWS

```hcl
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}
```

Do you still use version 5? Read the [upgrade guide](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/version-6-upgrade) before you change the number.

Sign in from a pipeline with a role and a short token (OIDC), not with stored keys. [GitHub Actions — Integrations](../../../github-actions/architecture/integrations/index.md) shows how to limit that role to your repository.

## Google Cloud

```hcl
provider "google" {
  project = var.gcp_project_id
  region  = var.gcp_region
}
```

To sign in from GitHub without a key file, create a pool and a provider **once**:

```bash
gcloud iam workload-identity-pools create "github-pool" \
  --project="${PROJECT_ID}" \
  --location="global"

gcloud iam workload-identity-pools providers create-oidc "github-provider" \
  --project="${PROJECT_ID}" \
  --location="global" \
  --workload-identity-pool="github-pool" \
  --issuer-uri="https://token.actions.githubusercontent.com" \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository,attribute.repository_owner=assertion.repository_owner" \
  --attribute-condition="assertion.repository_owner == '${GITHUB_ORG}'"
```

!!! danger "Never leave out the last line"
    All of GitHub uses the same issuer address. Google says that you [must limit access to your own organization](https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines). An older version of this page didn't have that line. If you used it, add the condition now with `update-oidc`.

## VMware vSphere

**The provider has moved** from `hashicorp/vsphere` to [`vmware/vsphere`](https://registry.terraform.io/providers/vmware/vsphere). The old address stays on version 2.12.0.

```hcl
terraform {
  required_providers {
    vsphere = {
      source  = "vmware/vsphere"
      version = "~> 2.18"
    }
  }
}

provider "vsphere" {
  vsphere_server       = var.vsphere_server
  user                 = var.vsphere_user
  password             = var.vsphere_password
  allow_unverified_ssl = false
}
```

Set the user and the password with the environment variables `TF_VAR_vsphere_user` and `TF_VAR_vsphere_password`.

**Move an existing setup:** change `source`, then run the commands below. The second one [changes the state](https://developer.hashicorp.com/terraform/cli/commands/state/replace-provider) and makes a backup copy first:

```bash
terraform state pull > state-before.json     # your own copy. It can hold secrets
terraform state replace-provider hashicorp/vsphere vmware/vsphere
terraform init -upgrade
terraform plan                               # should show no changes
```

**Make a VM from a template:**

```hcl
data "vsphere_datacenter" "dc" { name = "DC-PROD" }

data "vsphere_datastore" "ds" {
  name          = "VSAN-PROD-01"
  datacenter_id = data.vsphere_datacenter.dc.id
}

data "vsphere_compute_cluster" "cls" {
  name          = "Cluster-PROD"
  datacenter_id = data.vsphere_datacenter.dc.id
}

data "vsphere_network" "net" {
  name          = "VLAN-100-App"
  datacenter_id = data.vsphere_datacenter.dc.id
}

data "vsphere_virtual_machine" "tmpl" {
  name          = "rhel-9-template"
  datacenter_id = data.vsphere_datacenter.dc.id
}

resource "vsphere_virtual_machine" "app" {
  name             = "app-prod-01"
  resource_pool_id = data.vsphere_compute_cluster.cls.resource_pool_id
  datastore_id     = data.vsphere_datastore.ds.id
  guest_id         = data.vsphere_virtual_machine.tmpl.guest_id
  scsi_type        = data.vsphere_virtual_machine.tmpl.scsi_type
  firmware         = data.vsphere_virtual_machine.tmpl.firmware

  num_cpus = 4
  memory   = 8192

  network_interface {
    network_id   = data.vsphere_network.net.id
    adapter_type = data.vsphere_virtual_machine.tmpl.network_interface_types[0]
  }

  disk {
    label            = "disk0"
    size             = data.vsphere_virtual_machine.tmpl.disks[0].size
    thin_provisioned = data.vsphere_virtual_machine.tmpl.disks[0].thin_provisioned
  }

  clone {
    template_uuid = data.vsphere_virtual_machine.tmpl.id
    customize {
      linux_options {
        host_name = "app-prod-01"
        domain    = "example.com"
      }
      network_interface {
        ipv4_address = "10.100.0.11"
        ipv4_netmask = 24
      }
      ipv4_gateway = "10.100.0.1"
    }
  }
}
```

The firmware, disk and network card come from the template. If the firmware differs from the template, the VM may not start.

## HashiCorp Vault

A normal `data` source writes the password into the state. With Terraform 1.11 or later, and [version 5 or later of the Vault provider](https://github.com/hashicorp/terraform-provider-vault/releases/tag/v5.0.0), you can avoid that: read it with an `ephemeral` block, and pass it to a [write-only argument](https://developer.hashicorp.com/terraform/language/manage-sensitive-data/write-only) (the name ends with `_wo`):

```hcl
ephemeral "vault_kv_secret_v2" "db" {
  mount = "secret"
  name  = "platform/postgres"
}

resource "aws_db_instance" "app" {
  identifier        = "app-prod"
  engine            = "postgres"
  instance_class    = "db.t4g.medium"
  allocated_storage = 50
  storage_encrypted = true

  username            = "app_admin"
  password_wo         = ephemeral.vault_kv_secret_v2.db.data["password"]
  password_wo_version = 1

  deletion_protection       = true
  skip_final_snapshot       = false
  final_snapshot_identifier = "app-prod-final"
}
```

After you change the password in Vault, raise `password_wo_version` by one. Otherwise Terraform doesn't send the new password.

## GitHub settings

```hcl
terraform {
  required_providers {
    github = {
      source  = "integrations/github"
      version = "~> 6.2"
    }
  }
}

provider "github" {
  owner = "my-org"      # the token comes from GITHUB_TOKEN
}

resource "github_repository" "infra" {
  name                   = "platform-infra"
  visibility             = "private"
  delete_branch_on_merge = true
  archive_on_destroy     = true
}

resource "github_branch_protection" "main" {
  repository_id  = github_repository.infra.node_id
  pattern        = "main"
  enforce_admins = true

  required_pull_request_reviews {
    required_approving_review_count = 2
    dismiss_stale_reviews           = true
    require_code_owner_reviews      = true
  }

  required_status_checks {
    strict   = true
    contexts = ["terraform"]
  }
}
```

With `archive_on_destroy`, Terraform archives the repository instead of deleting it.

## GitHub Actions pipeline

```yaml
# .github/workflows/terraform.yml
name: Terraform
on:
  pull_request:
    paths: ['infra/**']
  push:
    branches: [main]
    paths: ['infra/**']

permissions:
  id-token: write
  contents: read
  pull-requests: write

concurrency: terraform-prod

jobs:
  terraform:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: infra/
    steps:
      - uses: actions/checkout@v7

      - uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: arn:aws:iam::123456789012:role/TerraformCIRole
          aws-region: eu-west-1

      - uses: hashicorp/setup-terraform@v4
        with:
          terraform_version: "1.17.3"

      - run: terraform init -input=false
      - run: terraform validate

      - name: Plan
        id: plan
        run: terraform plan -input=false -no-color -out=tfplan

      - name: Show the plan in the pull request
        if: github.event_name == 'pull_request'
        uses: actions/github-script@v9
        env:
          PLAN: ${{ steps.plan.outputs.stdout }}
        with:
          script: |
            const text = process.env.PLAN.slice(0, 60000);
            await github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: '### Terraform plan\n```\n' + text + '\n```'
            });

      - name: Apply
        if: github.ref == 'refs/heads/main' && github.event_name == 'push'
        run: terraform apply -input=false tfplan
```

- **The plan step must stop the job if it fails.** An older version of this page let the job go on, so a broken plan looked fine
- The plan goes into the script as an environment variable. If you paste it straight into the script, text in the plan can run as code
- The plan on `main` is a new one. It can differ from the one in the pull request, so use an `environment` with approval for production

## GitLab pipeline

```yaml
# .gitlab-ci.yml
variables:
  TF_ADDRESS: ${CI_API_V4_URL}/projects/${CI_PROJECT_ID}/terraform/state/production
  TF_HTTP_ADDRESS: ${TF_ADDRESS}
  TF_HTTP_LOCK_ADDRESS: ${TF_ADDRESS}/lock
  TF_HTTP_UNLOCK_ADDRESS: ${TF_ADDRESS}/lock
  TF_HTTP_LOCK_METHOD: POST
  TF_HTTP_UNLOCK_METHOD: DELETE
  TF_HTTP_USERNAME: gitlab-ci-token
  TF_HTTP_PASSWORD: ${CI_JOB_TOKEN}

stages: [validate, plan, apply]

.terraform:
  image:
    name: hashicorp/terraform:1.17.3
    entrypoint: [""]
  before_script:
    - cd infra
    - terraform init -input=false

validate:
  extends: .terraform
  stage: validate
  script:
    - terraform fmt -check
    - terraform validate

plan:
  extends: .terraform
  stage: plan
  script:
    - terraform plan -input=false -out=tfplan
  artifacts:
    paths: [infra/tfplan]
    access: developer
    expire_in: 1 day

apply:
  extends: .terraform
  stage: apply
  script:
    - terraform apply -input=false tfplan
  dependencies: [plan]
  rules:
    - if: $CI_COMMIT_BRANCH == "main"
      when: manual
```

The code also needs an empty `backend "http" {}` block inside `terraform { }`.

- **Use the `TF_HTTP_` variables, not `-backend-config`.** With `-backend-config`, the job's password is saved inside the plan. The next job then [can't lock the state](https://docs.gitlab.com/user/infrastructure/iac/troubleshooting), because that password no longer works
- GitLab needs `POST` to lock and `DELETE` to unlock. An older version of this page left that out

## Atlantis

```yaml
# atlantis.yaml
version: 3
projects:
  - name: platform-networking
    dir: infra/networking
    terraform_version: v1.17.3
    autoplan:
      enabled: true
      when_modified: ["**/*.tf", "**/*.tfvars", "../../modules/**/*.tf"]
    apply_requirements: [approved, mergeable]
```

A repository may set `apply_requirements` only if [the server allows it](https://www.runatlantis.io/docs/server-side-repo-config#repos-can-set-their-own-apply-requirements). It's safer to set it on the server. Then nobody can switch it off in a pull request.

## HCP Terraform (formerly Terraform Cloud)

```hcl
terraform {
  cloud {
    organization = "my-org"
    workspaces {
      name = "platform-networking-prod"
    }
  }
}
```

Start a run from a script:

```bash
curl --fail-with-body -sS \
  --header "Authorization: Bearer $TFC_TOKEN" \
  --header "Content-Type: application/vnd.api+json" \
  --request POST \
  --data '{
    "data": {
      "type": "runs",
      "attributes": { "message": "Started by the pipeline" },
      "relationships": {
        "workspace": { "data": { "type": "workspaces", "id": "ws-XXXXXXXXXXXXXXXX" } }
      }
    }
  }' \
  "https://app.terraform.io/api/v2/runs"
```

If the workspace has **auto-apply** on, this can change your systems without another question.

## Next

- [Design Standards](../design-standards/index.md)
