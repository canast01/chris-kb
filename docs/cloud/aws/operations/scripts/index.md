---
tags:
  - aws
  - operations
description: "Tested scripts for AWS: a daily report over several Regions, old access keys, and costs compared with the month before."
---
# AWS: Scripts

<div class="kb-summary">
Three small scripts that only read and never change anything. Use a role with the policy `ReadOnlyAccess`, and never write keys into a script.

*Applies to: AWS CLI v2 · bash · jq · Python 3 with boto3*
</div>

```d2
direction: right

s: "Schedule\nfor example each morning"
r: "Role\nReadOnlyAccess"
c: "Script"
o: "0: all good"
e: "1: mail or ticket"

s -> c
r -> c
c -> o
c -> e
```

## Before you begin

- `aws sts get-caller-identity` shows the right account.
- Test each script by hand before you schedule it.

## Daily report

It checks several Regions, prints only problems, and ends with 1 if there's one. If a command fails, it counts as a problem too, so an expired session never looks like a good result.

```bash
#!/usr/bin/env bash
# aws-daily.sh   Usage: REGIONS="eu-west-1 eu-central-1" ./aws-daily.sh
set -uo pipefail
export AWS_PAGER=""
REGIONS=${REGIONS:-eu-west-1}
bad=0

check() {   # check "title" command...
  local title=$1 out; shift
  if ! out=$("$@" --output text 2>&1); then
    echo "ERROR    $title: $out"; bad=1
  elif [ -n "$out" ] && [ "$out" != "None" ]; then
    echo "PROBLEM  $title"; echo "$out" | sed 's/^/         /'; bad=1
  else
    echo "ok       $title"
  fi
}

aws sts get-caller-identity --query Arn --output text || exit 2

for r in $REGIONS; do
  echo "== $r"
  check "alarms" aws cloudwatch describe-alarms --region "$r" --state-value ALARM --query 'MetricAlarms[].[AlarmName]'
  check "servers" aws ec2 describe-instance-status --region "$r" \
    --query 'InstanceStatuses[?InstanceStatus.Status==`impaired`||SystemStatus.Status==`impaired`].[InstanceId]'
  check "databases" aws rds describe-db-instances --region "$r" \
    --query 'DBInstances[?DBInstanceStatus!=`available`].[DBInstanceIdentifier,DBInstanceStatus]'
  check "unattached volumes" aws ec2 describe-volumes --region "$r" --filters Name=status,Values=available --query 'Volumes[].[VolumeId,Size]'
done
exit $bad
```

A database that's stopped on purpose also appears. Add its name to the query if you don't want to see it.

## Old access keys

It lists active keys that are older than 90 days, with their last use:

```python
#!/usr/bin/env python3
"""List active IAM access keys that are older than a number of days."""
import sys
from datetime import datetime, timezone

import boto3

limit = int(sys.argv[1]) if len(sys.argv) > 1 else 90
iam = boto3.client("iam")
now = datetime.now(timezone.utc)
found = 0

for page in iam.get_paginator("list_users").paginate():
    for user in page["Users"]:
        name = user["UserName"]
        for key in iam.list_access_keys(UserName=name)["AccessKeyMetadata"]:
            age = (now - key["CreateDate"]).days
            if key["Status"] != "Active" or age <= limit:
                continue
            used = iam.get_access_key_last_used(AccessKeyId=key["AccessKeyId"])["AccessKeyLastUsed"]
            last = used["LastUsedDate"].date() if "LastUsedDate" in used else "never"
            print(f"{name:30} {key['AccessKeyId']}  {age:5} days  last used: {last}  {used['ServiceName']}")
            found += 1

sys.exit(1 if found else 0)
```

What to do with them is on the page [Access keys](../../identity/access-keys/index.md). Deactivate first, and delete later.

## Costs compared with the month before

A running month is always cheaper than a full one. So this compares the last two **complete** months:

```bash
#!/usr/bin/env bash
# aws-cost-compare.sh
set -euo pipefail
read -r START MID END < <(python3 - <<'PY'
from datetime import date, timedelta
end = date.today().replace(day=1)
mid = (end - timedelta(days=1)).replace(day=1)
start = (mid - timedelta(days=1)).replace(day=1)
print(start, mid, end)
PY
)
echo "$START compared with $MID"
aws ce get-cost-and-usage --time-period "Start=$START,End=$END" --granularity MONTHLY \
  --metrics UnblendedCost --group-by Type=DIMENSION,Key=SERVICE --output json |
jq -r '
  [.ResultsByTime[] | [.Groups[] | {key: .Keys[0], value: (.Metrics.UnblendedCost.Amount | tonumber)}] | from_entries] as [$a, $b]
  | (($a + $b) | keys[]) as $s
  | {s: $s, a: ($a[$s] // 0), b: ($b[$s] // 0)}
  | select((.b - .a | fabs) >= 10)
  | [(.b - .a | round), (.a | round), (.b | round), .s] | @tsv' | sort -rn
```

The columns are difference, first month, second month and service. Differences below 10 aren't shown. Each call of the Cost Explorer API costs 0.01 dollar.

## Run it by itself

- On a server with a [role](../../identity/iam-roles/index.md#role-for-an-ec2-server), as a systemd timer.
- For all accounts, start it once for each account with a [profile that takes on a role](../../identity/cross-account-access/index.md#use-it).
- For real monitoring, use [CloudWatch alarms](../../monitoring/cloudwatch-alarms/index.md). A script that runs once a day is only an addition.

## Verify

- Run the report without a session. It has to end with 2, and not with "ok".
- Stop a test server's application, so that an alarm becomes red. The report has to show it.

## Sources

- [boto3: IAM](https://docs.aws.amazon.com/boto3/latest/reference/services/iam.html)
- [Cost Explorer API](https://docs.aws.amazon.com/cli/latest/reference/ce/get-cost-and-usage.html)

## See also

- [Health checks](../health-checks/index.md)
- [Automation scripts](../../../../automation/index.md)
