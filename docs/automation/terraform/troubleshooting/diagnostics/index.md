---
tags:
  - troubleshooting
  - terraform
description: "Find out where a Terraform problem is: code, versions, login, state or provider, with commands that only read."
---
# Terraform — Diagnostics

<div class="kb-summary">
Find out which part fails: your code, the versions, the login, the state or the provider.

*Applies to: Terraform 1.11 and later (current: 1.17.3)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24

v: "1. Is the code valid?"
i: "2. Does init work?"
l: "3. Is the login right?"
s: "4. Is the state right?"
p: "5. Read the plan"
d: "6. Debug log"
v -> i -> l -> s -> p -> d
```

## Before you begin

- **Know the message?** Look in [Known issues](../known-issues.md) first
- **Access:** read access to the project, the state and the cloud
- **Changes:** everything here only reads, except files in your own folder
- **Files:** a saved state, plan or debug log can hold passwords. Make them private, and delete them afterwards

```bash
umask 077
work=$(mktemp -d)
echo "$work"
```

New files are now readable only by you. Use this folder for everything below, not `/tmp` itself.

## 1. Is the Code Valid?

```bash
terraform version
terraform fmt -check -recursive
terraform validate
```

`validate` needs `terraform init` first. It checks the files, but asks no cloud. So `valid` doesn't mean that the apply will work.

## 2. Does Init Work?

```bash
terraform init -input=false -lockfile=readonly
terraform providers
```

| It fails at | Look at |
|---|---|
| The backend | Login, network, and the names in `backend.tf` |
| A provider | Proxy, the rules in `versions.tf`, and the lock file |
| A module | Access to Git or the private registry |

Test the storage without Terraform:

```bash
aws s3 ls s3://<bucket>/<folder>/
az storage blob list --account-name <account> --container-name <container> --auth-mode login --output table
```

## 3. Is the Login Right?

```bash
aws sts get-caller-identity
az account show
```

Is it the account that you expect? These commands show no secrets.

See which settings exist, without their values:

```bash
for name in AWS_PROFILE AWS_REGION AWS_ACCESS_KEY_ID ARM_CLIENT_ID ARM_SUBSCRIPTION_ID \
            GOOGLE_CREDENTIALS VSPHERE_SERVER VSPHERE_USER VSPHERE_PASSWORD; do
  if printenv "$name" > /dev/null; then echo "$name: set"; else echo "$name: not set"; fi
done
```

"Set" doesn't prove that the login works. It could also come from a file, a profile or a cloud role.

!!! danger "Commands that printed secrets removed"
    The old block **printed the values of login settings**. They could include AWS keys and session tokens, the Azure app's secret, the vSphere password or a Google key. It could also print part of a saved AWS login file, and the start of a Google token. Another command put the vSphere password in a web address. **Don't run the old commands again, or share their output.** If a secret may have been exposed, **contact the security team straight away and let them lead**. Keep the logs, and don't copy or share it. Deleting your copy doesn't make it safe again. This is general safety guidance. It wasn't checked against a vendor guide.

## 4. Is the State Right?

```bash
terraform workspace show
terraform state list | wc -l
terraform state show '<address>'
```

| What you see | Means |
|---|---|
| Far fewer objects than before | Wrong project, wrong workspace, or someone removed objects |
| An error about a lock | [The state is locked](../common-issues/index.md#the-state-is-locked) |
| Other values than in the cloud | Someone changed it outside Terraform. The next plan shows it |

Never edit the state by hand. If it's damaged, [go back to an older one](../../operations/backup-restore/index.md#go-back-to-an-older-state).

## 5. Read the Plan

```bash
terraform plan -input=false -lock=false -out="$work/tfplan"
terraform show -json "$work/tfplan" | jq -r '
  .resource_changes[] | select(.change.actions != ["no-op"])
  | "\(.change.actions | join("+"))\t\(.address)"'
```

`delete+create` or `create+delete` means that the object is replaced. The normal plan says why: look for `# forces replacement`.

`-lock=false` is fine for this plan. Never use it with `apply`.

## 6. Debug Log

```bash
TF_LOG=DEBUG TF_LOG_PATH="$work/debug.log" terraform plan -input=false -lock=false
grep -nE '\[ERROR\]|\[WARN\]' "$work/debug.log" | tail -20
```

- Only the provider: use `TF_LOG_PROVIDER=DEBUG` instead of `TF_LOG`
- `TRACE` shows even more
- Look for the **first** error. The later ones often follow from it
- The log can hold passwords and tokens. Read it before you share any of it

Terraform sees a circle (`Error: Cycle`)? Draw it. This needs Graphviz:

```bash
terraform graph -draw-cycles | dot -Tsvg > "$work/graph.svg"
```

## Clean Up

```bash
rm -r "${work:?}"
```

## See also

- [Common issues](../common-issues/index.md)
- [Health checks](../../operations/health-checks/index.md)
- [Escalation](../escalation/index.md)
