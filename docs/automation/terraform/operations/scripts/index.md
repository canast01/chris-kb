---
tags:
  - operations
  - terraform
description: "Two tested Terraform scripts: apply only the plan you have seen, with a limit for deletions, and check many projects for drift."
---
# Terraform — Scripts

<div class="kb-summary">
Two tested scripts, and short commands to look into a state or a plan.

*Applies to: Terraform 1.17 (checked with 1.17.3). Most of it is true from 1.11 on*
</div>

```d2
direction: right
p: "Plan and save"
c: "Count the\ndeletions"
q: "You confirm"
a: "Apply the\nsaved plan"
p -> c -> q -> a
```

!!! note "What was checked"
    The facts come from [HashiCorp's Terraform documentation](https://developer.hashicorp.com/terraform), read in December 2026. The commands for state, plans and workspaces, and both scripts, were tested with Terraform 1.17.3 and small local examples. **Nothing was run against a real cloud or vCenter.**

## Before you begin

- **Access:** the login for your cloud, and access to the state
- **Changes:** the first script changes things after you confirm. Everything else only reads
- **Names:** replace anything in `<angle_brackets>` with your own value

You need `bash` and `jq`. On Windows, use WSL.

## Change One Project Safely

It plans, lists everything that would be deleted, and asks you. Then it applies **exactly this plan**. If more objects would be deleted than you allow, it stops. The normal limit is 0.

```bash
#!/usr/bin/env bash
# Plan, show, ask, then apply exactly what was shown.
# Use: ./tf-change.sh <folder> [max_deletes]
set -euo pipefail
dir=${1:?Give the folder with the .tf files}
max_deletes=${2:-0}

umask 077
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

terraform -chdir="$dir" init -input=false -lockfile=readonly >/dev/null
echo "Folder: $dir   Workspace: $(terraform -chdir="$dir" workspace show)"

code=0
terraform -chdir="$dir" plan -input=false -detailed-exitcode -out="$work/tfplan" || code=$?
case $code in
  0) echo "Nothing to do."; exit 0 ;;
  2) ;;
  *) echo "The plan failed." >&2; exit 1 ;;
esac

deletes=$(terraform -chdir="$dir" show -json "$work/tfplan" |
  jq -r '.resource_changes[]? | select(.change.actions | index("delete")) | .address')
count=$(printf '%s' "$deletes" | grep -c . || true)
if [ "$count" -gt 0 ]; then
  echo "This plan DELETES or REPLACES $count object(s):"
  printf '%s\n' "$deletes" | sed 's/^/  /'
fi
if [ "$count" -gt "$max_deletes" ]; then
  echo "The limit is $max_deletes. Nothing was changed." >&2
  exit 1
fi

read -r -p "Type the folder name to apply this plan: " answer
[ "$answer" = "$(basename "$dir")" ] || { echo "Stopped. Nothing was changed."; exit 1; }
terraform -chdir="$dir" apply -input=false "$work/tfplan"
```

Save it as `tf-change.sh`, then:

```bash
chmod +x tf-change.sh
./tf-change.sh envs/test/network
./tf-change.sh envs/test/network 2
```

The second one allows up to 2 deletions. An object that's replaced counts too.

- You type the name of the folder, and not just "yes". That helps you notice when you're in the wrong one
- The plan file is private, and is deleted at the end

## Check Many Projects for Drift

It looks for changes that were made outside Terraform. It changes nothing.

```bash
#!/usr/bin/env bash
# Look for changes that were made outside Terraform. It changes nothing.
# Use: ./tf-drift.sh <folder> [<folder> ...]
# Exit code: 0 = all the same, 2 = something differs, 1 = a check failed
set -uo pipefail
[ $# -gt 0 ] || { echo "Give at least one folder" >&2; exit 1; }
log=$(mktemp)
trap 'rm -f "$log"' EXIT
drift=0 failed=0
for dir in "$@"; do
  code=0
  { terraform -chdir="$dir" init -input=false -no-color -lockfile=readonly &&
    terraform -chdir="$dir" plan -input=false -lock=false -no-color -detailed-exitcode; } >"$log" 2>&1 || code=$?
  case $code in
    0) echo "SAME     $dir" ;;
    2) echo "DIFFERS  $dir: $(grep -E '^Plan:' "$log" || echo 'see the plan')"; drift=1 ;;
    *) echo "FAILED   $dir: $(grep -m1 -E 'Error:' "$log")"; failed=1 ;;
  esac
done
[ $failed -eq 0 ] || exit 1
[ $drift -eq 0 ] || exit 2
```

```bash
chmod +x tf-drift.sh
./tf-drift.sh envs/prod/*/
```

| Line | Means |
|---|---|
| `SAME` | The real objects match the code |
| `DIFFERS` | They don't. See [Something Differs](../health-checks/index.md#something-differs) |
| `FAILED` | The check itself didn't work. **You don't know** if something differs |

To run it every day, use a login that can only read. See [how to schedule a job](../../../python/operations/procedures/index.md#run-it-on-a-schedule). Let it raise an alert for every result that isn't 0.

## Look Into the State

How many objects of each type, with all modules:

```bash
terraform show -json | jq -r '
  [.values.root_module | recurse(.child_modules[]?) | .resources[]?
   | select(.mode == "managed") | .type]
  | group_by(.) | map("\(length)\t\(.[0])") | .[]'
```

The address of every object, with all modules:

```bash
terraform state list
```

## Look Into a Plan

What would happen to each object, without the ones that stay the same:

```bash
terraform show -json change.tfplan | jq -r '
  .resource_changes[] | select(.change.actions != ["no-op"])
  | "\(.change.actions | join("+"))\t\(.address)"'
```

The JSON shows passwords in plain text. Don't put it in a ticket.

## Verify

- With a wrong answer, `tf-change.sh` says `Nothing was changed`
- In a test project, a plan that deletes something stops at the limit
- `tf-drift.sh` shows `DIFFERS` after you change something by hand

## See also

- [Procedures](../procedures/index.md)
- [Health checks](../health-checks/index.md)
- [CLI reference](../cli-reference/index.md)
