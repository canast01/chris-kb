---
tags:
  - operations
  - terraform
description: "Install Terraform on Linux, macOS and Windows, and upgrade Terraform and its providers step by step without surprises in production."
---
# Terraform — Install & Upgrade

<div class="kb-summary">
Install Terraform, and upgrade it and its providers without surprises.

*Applies to: Terraform 1.17 (checked with 1.17.3). Most of it is true from 1.11 on*
</div>

```d2
direction: down
a: "Plan shows no changes"
b: "Upgrade in a branch"
q: "Still no changes?" {shape: diamond}
c: "Merge"
d: "Read the provider's guide\nand fix the code"
a -> b -> q
q -> c: "Yes"
q -> d: "No"
d -> q
```

!!! note "What was checked"
    The facts come from [HashiCorp's Terraform documentation](https://developer.hashicorp.com/terraform), read in December 2026. The commands for state, plans and workspaces, and both scripts, were tested with Terraform 1.17.3 and small local examples. **Nothing was run against a real cloud or vCenter.**

## Before you begin

- **Access:** an administrator account on your computer, or your own folder for the program
- **Changes:** test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## Install

=== "Ubuntu and Debian"

    ```bash
    apt-get update && apt-get install -y gnupg curl lsb-release
    curl -fsSL https://apt.releases.hashicorp.com/gpg | gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" > /etc/apt/sources.list.d/hashicorp.list
    apt-get update && apt-get install -y terraform
    ```

    Run this as root.

=== "RHEL"

    ```bash
    dnf install -y dnf-plugins-core
    dnf config-manager --add-repo https://rpm.releases.hashicorp.com/RHEL/hashicorp.repo
    dnf install -y terraform
    ```

    Run this as root.

=== "macOS"

    ```bash
    brew tap hashicorp/tap
    brew install hashicorp/tap/terraform
    ```

=== "Windows"

    ```powershell
    winget install --id Hashicorp.Terraform --exact
    ```

=== "Without a package"

    Terraform is one file. Download it, check it, and put it in your path:

    ```bash
    v=1.17.3
    curl -fsSO "https://releases.hashicorp.com/terraform/$v/terraform_${v}_linux_amd64.zip"
    curl -fsSO "https://releases.hashicorp.com/terraform/$v/terraform_${v}_SHA256SUMS"
    sha256sum --check --ignore-missing "terraform_${v}_SHA256SUMS"
    unzip "terraform_${v}_linux_amd64.zip" terraform
    ```

    The check must say `OK`.

Several projects with different versions? Use a version manager, such as [tfenv](https://github.com/tfutils/tfenv).

## Two Different Upgrades

| | Terraform itself | A provider, such as `aws` |
|---|---|---|
| Set in | `required_version` | `required_providers`, and the lock file |
| Risk | Small within 1.x. HashiCorp promises that your code keeps working | **Bigger.** A new main version, such as 6 to 7, changes names and default values |
| Going back | Not always possible: a newer version may write the state in a new way | Often hard after an apply |

Do them **one at a time**. Then you know what caused a difference.

## Upgrade Terraform

1. The plan must show `No changes` before you start.
2. Read the [release notes](https://github.com/hashicorp/terraform/releases).
3. Install the new version, and test it in a test project.
4. Change `required_version` and the version in your pipeline, in a branch.
5. Plan again. It must still show `No changes`.
6. Merge, and tell your team. Now everyone needs the new version.

## Upgrade a Provider

1. The plan must show `No changes` before you start.
2. For a new main version, read its upgrade guide in the [Terraform Registry](https://registry.terraform.io/browse/providers). Go through one main version at a time.
3. In a branch, change the version in `versions.tf`. Then:

    ```bash
    terraform init -upgrade
    git diff .terraform.lock.hcl
    ```

4. If your team or pipeline uses other systems than you, add their checksums:

    ```bash
    terraform providers lock -platform=linux_amd64 -platform=darwin_arm64 -platform=windows_amd64
    ```

5. Plan. Don't use `-refresh=false` here. **If the plan wants to replace something, stop,** and look it up in the guide.
6. Commit `versions.tf` **and** `.terraform.lock.hcl`. Start with the test environment, and wait some days before production.

**To go back before you applied:** undo the change in Git, and run `terraform init` again.

## Verify

```bash
terraform version
terraform plan
```

- The right version, also in the pipeline
- `No changes`

## See also

- [Environment setup](../../deploy/index.md)
- [Release notes](../../release-notes.md)
- [HashiCorp: the 1.x promises](https://developer.hashicorp.com/terraform/language/v1-compatibility-promises)
