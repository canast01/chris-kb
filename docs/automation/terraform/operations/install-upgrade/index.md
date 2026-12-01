---
tags:
  - operations
  - terraform
---
# Terraform — Install & Upgrade

```bash
# Ubuntu / Debian — via HashiCorp apt repo
sudo apt-get update && sudo apt-get install -y gnupg software-properties-common curl
curl -fsSL https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] \
  https://apt.releases.hashicorp.com $(grep -oP '(?<=UBUNTU_CODENAME=).*' /etc/os-release || lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt-get update && sudo apt-get install terraform

# Verify
terraform version
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/install
terraform version then prints "Terraform v<version>" and "on linux_amd64" (https://developer.hashicorp.com/terraform/cli/commands/version); the current release is 1.17.2.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `E: Could not resolve 'apt.releases.hashicorp.com'` | Verify internet connectivity and DNS resolution with `nslookup apt.releases.hashicorp.com`. |
    | `gpg: can't connect to the GPG agent: IPC connect call failed` | Run `gpg-connect-agent reloadagent /bye` or restart the gpg-agent service. |
    | `E: Unable to locate package terraform` | Ensure the HashiCorp repository was added correctly by running `grep hashicorp /etc/apt/sources.list.d/*.list` and verify the GPG key import succeeded. |
```bash
# Check current version
terraform version

# Linux — upgrade via apt
sudo apt-get update && sudo apt-get install terraform

# macOS
brew upgrade hashicorp/tap/terraform

# After upgrade — re-init existing workspaces
terraform init -upgrade
```

```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/install and https://developer.hashicorp.com/terraform/cli/commands/init
terraform version shows an "out of date" notice pointing to https://developer.hashicorp.com/terraform/install when a newer release exists.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Failed to query available provider packages` | Ensure your network connectivity is stable and check that your Terraform registry credentials are valid if using a private registry. |
    | `Error: Incompatible provider version` | Run `terraform init -upgrade` to fetch compatible provider versions matching your configuration. |
```bash
# Upgrade all providers to latest allowed by version constraints
terraform init -upgrade

# Check what changed
terraform providers
```
```hcl
terraform {
  required_version = ">= 1.6, < 2.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    vsphere = {
      source  = "hashicorp/vsphere"
      version = ">= 2.5"
    }
  }
}
```

```d2
direction: right

plan: "Plan" {shape: oval}
verify: "Verify" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> verify
verify -> validate
```

## Before you begin

- **Access:** Provider credentials configured (env vars or credential files; `terraform login` only stores an HCP Terraform / Terraform Enterprise API token)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Terraform — Deploy](../../deploy/)
