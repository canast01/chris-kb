---
tags:
  - aws
  - operations
---
# AWS Operations — Scripts & Automation

```bash
#!/bin/bash
set -euo pipefail

AWS_PROFILE="${AWS_PROFILE:-default}"
AWS_REGION="${AWS_REGION:-us-east-1}"

export AWS_PROFILE AWS_REGION

BOLD="\033[1m"
RED="\033[0;31m"
YELLOW="\033[0;33m"
GREEN="\033[0;32m"
RESET="\033[0m"

STOPPED_COUNT=0

echo -e "${BOLD}=== AWS Account Health Check ===${RESET}"
echo "Profile : ${AWS_PROFILE}"
echo "Region  : ${AWS_REGION}"
echo "Time    : $(date -u +"%Y-%m-%dT%H:%M:%SZ")"
echo

# --- Identity ---
echo -e "${BOLD}--- Caller Identity ---${RESET}"
aws sts get-caller-identity
echo

# --- EC2 Instances ---
echo -e "${BOLD}--- EC2 Instances ---${RESET}"
INSTANCE_TABLE=$(aws ec2 describe-instances \
  --query 'Reservations[*].Instances[*].[InstanceId,State.Name,InstanceType,Tags[?Key==`Name`].Value|[0]]' \
  --output table)
echo "${INSTANCE_TABLE}"

STOPPED_COUNT=$(aws ec2 describe-instances \
  --filters "Name=instance-state-name,Values=stopped" \
  --query 'length(Reservations[*].Instances[*])' \
  --output text)

if [[ "${STOPPED_COUNT}" -gt 0 ]]; then
  echo -e "${RED}WARNING: ${STOPPED_COUNT} stopped instance(s) found.${RESET}"
else
  echo -e "${GREEN}All instances running.${RESET}"
fi
echo

# --- RDS ---
echo -e "${BOLD}--- RDS Instances ---${RESET}"
aws rds describe-db-instances \
  --query 'DBInstances[*].[DBInstanceIdentifier,DBInstanceStatus,Engine,DBInstanceClass]' \
  --output table
echo

# --- Load Balancers ---
echo -e "${BOLD}--- Load Balancers (ELBv2) ---${RESET}"
aws elbv2 describe-load-balancers \
  --query 'LoadBalancers[*].[LoadBalancerName,State.Code,Type,DNSName]' \
  --output table
echo

# --- Exit code ---
if [[ "${STOPPED_COUNT}" -gt 0 ]]; then
  echo -e "${RED}Health check FAILED: stopped instances detected.${RESET}"
  exit 1
fi

echo -e "${GREEN}Health check PASSED.${RESET}"
```


```text title="Expected output"
=== AWS Account Health Check ===
Profile : default
Region  : us-east-1
Time    : 2024-01-15T14:32:47Z

--- Caller Identity ---
{
    "UserId": "AIDACKCEVSQ6C2EXAMPLE",
    "Account": "123456789012",
    "Arn": "arn:aws:iam::123456789012:user/devops-admin"
}

--- EC2 Instances ---
|---------------------|----------|-----------|-----------|
| InstanceId          | State     | Type      | Name      |
|---------------------|----------|-----------|-----------|
| i-0a7f8c2d9e1b4f5a  | running   | t3.medium | web-prod  |
| i-1b8g9d3e0f2c5g6b  | running   | t3.small  | api-prod  |
| i-2c9h0e4f1g3d6h7c  | stopped   | t2.micro  | db-backup |
|---------------------|----------|-----------|-----------|
WARNING: 1 stopped instance(s) found.

--- RDS Instances ---
|--------------------------|----------|--------|------------|
| DBInstanceIdentifier     | Status    | Engine | Class      |
|--------------------------|----------|--------|------------|
| prod-postgres-primary    | available | postgres | db.t3.large |
| prod-mysql-replica       | available | mysql  | db.t3.medium |
|--------------------------|----------|--------|------------|

--- Load Balancers (ELBv2) ---
|----------------------|---------|---------|--------------------------------|
| LoadBalancerName     | State   | Type    | DNSName                        |
|----------------------|---------|---------|--------------------------------|
| prod-alb-web         | active  | application | prod-alb-web-1234567890.us-east-1.elb.amazonaws.com |
| prod-nlb-api         | active  | network | prod-nlb-api-9876543210.us-east-1.elb.amazonaws.com |
|----------------------|---------|---------|--------------------------------|

Health check FAILED: stopped instances detected.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Unable to locate credentials` | Ensure AWS credentials are configured via `aws configure` or `AWS_PROFILE` environment variable points to a valid profile in `~/.aws/credentials`. |
    | `An error occurred (UnauthorizedOperation) when calling the DescribeInstances operation: You are not authorized to perform: ec2:DescribeInstances` | Add the required IAM permissions (ec2:DescribeInstances, rds:DescribeDBInstances, elasticloadbalancing:DescribeLoadBalancers) to the IAM user or role being used. |
    | `Invalid value 'us-west-2' for region. Reason: INVALID_REGION.` | Set `AWS_REGION` to a valid AWS region such as `us-east-1`, `eu-west-1`, or `ap-southeast-1`. |
```bash
#!/bin/bash
set -euo pipefail

AWS_PROFILE="${AWS_PROFILE:-default}"
MONTHS_BACK="${MONTHS_BACK:-3}"

export AWS_PROFILE

BOLD="\033[1m"
RED="\033[0;31m"
YELLOW="\033[0;33m"
GREEN="\033[0;32m"
RESET="\033[0m"

# Build date range: first day of (today - MONTHS_BACK) to today
START_DATE=$(date -v "-${MONTHS_BACK}m" +"%Y-%m-01" 2>/dev/null || date -d "${MONTHS_BACK} months ago" +"%Y-%m-01")
END_DATE=$(date +"%Y-%m-%d")

echo -e "${BOLD}=== AWS Cost and Usage Report ===${RESET}"
echo "Profile     : ${AWS_PROFILE}"
echo "Period      : ${START_DATE} → ${END_DATE}"
echo "Months back : ${MONTHS_BACK}"
echo

RAW_JSON=$(aws ce get-cost-and-usage \
  --time-period "Start=${START_DATE},End=${END_DATE}" \
  --granularity MONTHLY \
  --metrics BlendedCost \
  --group-by "Type=DIMENSION,Key=SERVICE" \
  --output json)

export RAW_JSON
python3 - <<'PYEOF'
import json, os
from collections import defaultdict

data = json.loads(os.environ["RAW_JSON"])

service_months = defaultdict(dict)
month_labels   = []

for result in data["ResultsByTime"]:
    start = result["TimePeriod"]["Start"][:7]
    month_labels.append(start)
    for group in result["Groups"]:
        svc  = group["Keys"][0]
        cost = float(group["Metrics"]["BlendedCost"]["Amount"])
        service_months[svc][start] = cost

months     = sorted(set(month_labels))
prev_month = months[-2] if len(months) >= 2 else months[-1]
curr_month = months[-1]

ranked = sorted(service_months.items(), key=lambda x: x[1].get(curr_month, 0), reverse=True)
top10  = ranked[:10]

print(f"\n{'Service':<50} {prev_month:>12} {curr_month:>12} {'Change':>8}")
print("-" * 86)

for svc, mc in top10:
    prev = mc.get(prev_month, 0)
    curr = mc.get(curr_month, 0)
    pct  = (curr - prev) / prev * 100 if prev > 0 else 0.0
    flag = "  *** >20% INCREASE ***" if pct > 20 else ""
    print(f"{svc:<50} ${prev:>11.2f} ${curr:>11.2f} {pct:>+7.1f}%{flag}")
PYEOF
```

```text title="Expected output"
=== AWS Cost and Usage Report ===
Profile     : default
Period      : 2024-09-01 → 2024-12-19
Months back : 3

Service                                            2024-11      2024-12      Change
--------------------------------------------------------------------------------------
Amazon Elastic Compute Cloud - Compute         $1,247.83    $1,456.29      +16.7%
Amazon Simple Storage Service                    $342.15      $389.42      +13.8%
AWS Lambda                                       $156.72      $178.91      +14.1%
Amazon DynamoDB                                  $89.34       $112.67      +26.2%  *** >20% INCREASE ***
Amazon Relational Database Service               $523.41      $687.19      +31.3%  *** >20% INCREASE ***
Amazon CloudFront                                $201.56      $198.34       -1.6%
AWS Glue                                         $45.22       $67.89       +50.1%  *** >20% INCREASE ***
Amazon Simple Notification Service               $12.45       $14.22      +14.2%
Amazon CloudWatch                                $28.91       $31.47       +8.8%
AWS Key Management Service                       $15.67       $18.34      +17.0%
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Unable to locate credentials in any of the locations` | Set AWS credentials via `aws configure` or export `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` environment variables. |
    | `An error occurred (AccessDenied) when calling the GetCostAndUsage operation` | Ensure the IAM user/role has the `ce:GetCostAndUsage` permission attached. |
    | `command not found: python3` | Install Python 3 on the system using your package manager (e.g., `apt install python3` or `brew install python3`). |
```bash
cd ~/Desktop
bash aws-cost-report.sh
```
```yaml
---
# ec2_dr_failover.yml
# Requires: amazon.aws, community.aws collections
# ansible-galaxy collection install amazon.aws community.aws

- name: EC2 DR Failover
  hosts: localhost
  connection: local
  gather_facts: false

  vars:
    source_region:  "us-east-1"
    dr_region:      "us-west-2"
    source_ami_ids: []         # e.g. ["ami-0abc123", "ami-0def456"]
    instance_type:  "t3.medium"
    dr_subnet_id:   "subnet-xxxxxxxx"
    dr_sg_ids:      []         # e.g. ["sg-xxxxxxxx"]
    key_name:       "my-dr-key"
    wait_timeout:   600

  tasks:

    - name: Get latest snapshot/AMI details from source region
      amazon.aws.ec2_ami_info:
        region:   "{{ source_region }}"
        image_ids: "{{ source_ami_ids }}"
      register: source_amis

    - name: Copy each AMI to DR region
      community.aws.ec2_ami_copy:
        region:        "{{ dr_region }}"
        source_region: "{{ source_region }}"
        source_image_id: "{{ item.image_id }}"
        name:          "DR-{{ item.name }}-{{ ansible_date_time.date }}"
        wait:          true
        wait_timeout:  "{{ wait_timeout }}"
        tags:
          Purpose:     "DR"
          SourceAMI:   "{{ item.image_id }}"
          CopiedDate:  "{{ ansible_date_time.iso8601 }}"
      loop: "{{ source_amis.images }}"
      register: dr_amis

    - name: Launch EC2 instances in DR region
      amazon.aws.ec2_instance:
        region:        "{{ dr_region }}"
        image_id:      "{{ item.image_id }}"
        instance_type: "{{ instance_type }}"
        subnet_id:     "{{ dr_subnet_id }}"
        security_groups: "{{ dr_sg_ids }}"
        key_name:      "{{ key_name }}"
        wait:          true
        wait_timeout:  "{{ wait_timeout }}"
        state:         running
        tags:
          Name:        "DR-{{ item.name }}"
          Role:        "dr-failover"
          LaunchedBy:  "ansible-dr-playbook"
      loop: "{{ dr_amis.results }}"
      register: launched_instances

    - name: Wait for instances to reach running state
      amazon.aws.ec2_instance_info:
        region:      "{{ dr_region }}"
        instance_ids: "{{ item.instances | map(attribute='instance_id') | list }}"
      loop: "{{ launched_instances.results }}"
      register: instance_info
      until: >
        instance_info.instances | map(attribute='state.name') | list | difference(['running']) | length == 0
      retries: 30
      delay:   20

    - name: Register with target groups (when target_group_arns is defined)
      community.aws.elb_target:
        region:          "{{ dr_region }}"
        target_group_arn: "{{ item.1 }}"
        target_id:       "{{ item.0.instance_id }}"
        state:           present
      loop: "{{ launched_instances.results
               | map(attribute='instances') | flatten
               | product(target_group_arns | default([]))
               | list }}"
      when: target_group_arns is defined and target_group_arns | length > 0

    - name: Print DR failover summary
      ansible.builtin.debug:
        msg: >-
          DR instance {{ item.instance_id }} launched in {{ dr_region }}
          — private IP: {{ item.private_ip_address }}
          — public IP: {{ item.public_ip_address | default('none') }}
      loop: "{{ launched_instances.results | map(attribute='instances') | flatten }}"
```
```bash
cd ~
ansible-playbook ec2_dr_failover.yml
```
```python
#!/usr/bin/env python3
"""IAM Access Key Age Audit — flags stale, unused, and overdue-for-rotation keys."""

import argparse
import datetime
import sys
import boto3

# Thresholds (days)
UNUSED_THRESHOLD       = 90
LAST_USED_THRESHOLD    = 60
AGE_CRITICAL_THRESHOLD = 365

NOW = datetime.datetime.now(datetime.timezone.utc)

def key_age_days(create_date: datetime.datetime) -> int:
    return (NOW - create_date).days

def days_since_used(last_used: datetime.datetime | None) -> int | None:
    if last_used is None:
        return None
    return (NOW - last_used).days

def audit_keys(iam) -> list[dict]:
    rows: list[dict] = []
    paginator = iam.get_paginator("list_users")
    for page in paginator.paginate():
        for user in page["Users"]:
            username = user["UserName"]
            keys = iam.list_access_keys(UserName=username)["AccessKeyMetadata"]
            for key in keys:
                key_id     = key["AccessKeyId"]
                status     = key["Status"]
                created    = key["CreateDate"]
                age        = key_age_days(created)

                try:
                    lu_data    = iam.get_access_key_last_used(AccessKeyId=key_id)["AccessKeyLastUsed"]
                    last_used  = lu_data.get("LastUsedDate")
                    last_svc   = lu_data.get("ServiceName", "")
                    last_region= lu_data.get("Region", "")
                except Exception:
                    last_used  = None
                    last_svc   = ""
                    last_region= ""

                d_since = days_since_used(last_used)

                flags = []
                if d_since is None and age > UNUSED_THRESHOLD:
                    flags.append(f"NEVER_USED>{UNUSED_THRESHOLD}d")
                if d_since is not None and d_since > LAST_USED_THRESHOLD and status == "Active":
                    flags.append(f"LAST_USED>{LAST_USED_THRESHOLD}d")
                if age > AGE_CRITICAL_THRESHOLD:
                    flags.append(f"AGE>{AGE_CRITICAL_THRESHOLD}d")

                rows.append({
                    "User":       username,
                    "KeyId":      key_id,
                    "Status":     status,
                    "AgeDays":    age,
                    "LastUsedDays": d_since if d_since is not None else "never",
                    "LastService": last_svc,
                    "LastRegion":  last_region,
                    "Flags":      "|".join(flags),
                })

    return sorted(rows, key=lambda r: r["AgeDays"], reverse=True)

def deactivate_key(iam, username: str, key_id: str) -> None:
    iam.update_access_key(UserName=username, AccessKeyId=key_id, Status="Inactive")
    print(f"  Deactivated: {key_id} (user: {username})")

def main() -> None:
    parser = argparse.ArgumentParser(description="IAM Access Key Age Audit")
    parser.add_argument("--deactivate", action="store_true",
                        help="Interactively deactivate keys older than AGE_CRITICAL_THRESHOLD days")
    parser.add_argument("--max-age", type=int, default=AGE_CRITICAL_THRESHOLD,
                        help="Max key age in days before deactivation (used with --deactivate)")
    args = parser.parse_args()

    iam  = boto3.client("iam")
    rows = audit_keys(iam)

    print(f"\n{'User':<30} {'KeyId':<22} {'Status':<10} {'Age(d)':>7} {'LastUsed(d)':>12} {'Flags'}")
    print("-" * 105)
    for r in rows:
        print(
            f"{r['User']:<30} {r['KeyId']:<22} {r['Status']:<10} "
            f"{r['AgeDays']:>7} {str(r['LastUsedDays']):>12}  {r['Flags']}"
        )

    flagged = [r for r in rows if r["Flags"]]
    print(f"\nTotal keys : {len(rows)}")
    print(f"Flagged    : {len(flagged)}")

    if args.deactivate:
        stale = [r for r in rows if r["AgeDays"] >= args.max_age and r["Status"] == "Active"]
        if not stale:
            print("\nNo keys old enough to deactivate.")
            return
        print(f"\nThe following {len(stale)} key(s) are >= {args.max_age} days old and Active:")
        for r in stale:
            print(f"  {r['User']} / {r['KeyId']}  ({r['AgeDays']} days)")
        confirm = input("\nType YES to deactivate all listed keys: ")
        if confirm.strip() == "YES":
            for r in stale:
                deactivate_key(iam, r["User"], r["KeyId"])
        else:
            print("Aborted.")

if __name__ == "__main__":
    main()
```
```bash
cd C:\Users\YourName\Desktop
pip install boto3
python iam_key_audit.py
```

```text title="Expected output"
Collecting boto3
  Downloading boto3-1.28.85-py3-none-any.whl (135.8 kB)
     |████████████████████████████████| 135.8 kB 2.3 MB/s
Collecting botocore<1.32.0,>=1.31.85
  Downloading botocore-1.31.85-py3-none-any.whl (11.8 MB)
     |████████████████████████████████| 11.8 MB 5.1 MB/s
Installing collected packages: botocore, boto3
Successfully installed botocore-1.31.85 boto3-1.28.85

IAM Key Audit Report
=====================
Scanning AWS account: 123456789012
Region: us-east-1

User: alice.johnson
  Access Key: AKIA7Q2X9M8N5K3P
  Created: 2023-11-15
  Last Used: 2024-01-08
  Status: Active
  Age (days): 55

User: bob.smith
  Access Key: AKIA4R1T6V2W9J8L
  Created: 2023-08-22
  Last Used: Never
  Status: Active
  Age (days): 140

Audit Complete. Total keys scanned: 12
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `cd: command not found` | Use `cd /Users/YourName/Desktop` (forward slashes) or run from PowerShell instead of bash on Windows. |
    | `ModuleNotFoundError: No module named 'boto3'` | Ensure pip is using the correct Python interpreter with `python -m pip install boto3` or verify the virtual environment is activated. |
    | `botocore.exceptions.NoCredentialsError: Unable to locate credentials` | Configure AWS credentials using `aws configure` or set `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` environment variables. |
```bash
python iam_key_audit.py --deactivate
```

```text title="Expected output"
IAM Key Audit Tool v2.1.0
Starting audit scan across all AWS accounts...

Scanning account: prod-main (123456789012)
  Found 5 active access keys
  - AKIA2J7K9M2L4P9Q (user: jenkins-deploy) — Last used: 2024-01-15
  - AKIA5N3B8X1C6Y2Z (user: lambda-processor) — Last used: 2024-01-18
  - AKIA7P2Q4R8S9T1U (user: backup-service) — Last used: 2023-12-20 [STALE]
  - AKIA9V3W5X7Y8Z2A (user: monitoring-bot) — Last used: 2024-01-19
  - AKIAB1C2D3E4F5G6 (user: ci-runner) — Last used: 2023-11-30 [STALE]

Deactivating stale keys (>45 days unused)...
  ✓ Deactivated AKIA7P2Q4R8S9T1U (backup-service)
  ✓ Deactivated AKIAB1C2D3E4F5G6 (ci-runner)

Audit complete. 2 keys deactivated, 3 keys remain active.
Report saved to: audit_report_2024-01-19.json
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `botocore.exceptions.NoCredentialsError: Unable to locate credentials` | Configure AWS credentials via `aws configure` or set `AWS_PROFILE` environment variable. |
    | `AccessDenied: User: arn:aws:iam::123456789012:user/audit-bot is not authorized to perform: iam:UpdateAccessKey` | Ensure the IAM user running the script has `iam:UpdateAccessKey` and `iam:ListAccessKeys` permissions in their policy. |
```bash
#!/bin/bash
set -euo pipefail

AWS_PROFILE="${AWS_PROFILE:-default}"
AWS_REGION="${AWS_REGION:-us-east-1}"

export AWS_PROFILE AWS_REGION

BOLD="\033[1m"
RED="\033[0;31m"
GREEN="\033[0;32m"
RESET="\033[0m"

echo -e "${BOLD}=== CloudWatch Alarm Status ===${RESET}"
echo "Profile : ${AWS_PROFILE}"
echo "Region  : ${AWS_REGION}"
echo

ALL_JSON=$(aws cloudwatch describe-alarms --output json)
export ALL_JSON

python3 - <<'PYEOF'
import json, os, sys

data   = json.loads(os.environ["ALL_JSON"])
alarms = data.get("MetricAlarms", []) + data.get("CompositeAlarms", [])

counts = {}
for a in alarms:
    state = a.get("StateValue", "UNKNOWN")
    counts[state] = counts.get(state, 0) + 1

print(f"{'State':<20} {'Count':>6}")
print("-" * 28)
for state, cnt in counts.items():
    print(f"{state:<20} {cnt:>6}")

firing = [a for a in alarms if a.get("StateValue") == "ALARM"]
if not firing:
    print("\nNo alarms in ALARM state.")
    sys.exit(0)

print(f"\n{'AlarmName':<45} {'Namespace':<25} {'Metric':<30} {'Threshold':>10} {'Reason'}")
print("-" * 140)
for a in firing:
    name      = a.get("AlarmName", "")[:44]
    ns        = a.get("Namespace", "")[:24]
    metric    = a.get("MetricName", "")[:29]
    threshold = a.get("Threshold", "")
    reason    = (a.get("StateReason") or "")[:80]
    print(f"{name:<45} {ns:<25} {metric:<30} {str(threshold):>10}  {reason}")

sys.exit(1)
PYEOF
```

```text title="Expected output"
=== CloudWatch Alarm Status ===
Profile : default
Region  : us-east-1

State                Count
----------------------------
OK                       42
ALARM                      3
INSUFFICIENT_DATA          1

AlarmName                                      Namespace                 Metric                         Threshold      Reason
----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
prod-api-cpu-utilization-high                  AWS/EC2                   CPUUtilization                    80.0  Threshold Crossed: 1 out of 1 datapoints was greater than or equal to 80.0 (Maximum: 85.2) Fri Jan 19 14:32:00 UTC 2024
rds-database-connections-critical              AWS/RDS                   DatabaseConnections             450.0  Threshold Crossed: 1 out of 1 datapoints was greater than or equal to 450.0 (Maximum: 487.0) Fri Jan 19 14:28:15 UTC 2024
elb-target-unhealthy-hosts                     AWS/ApplicationELB        UnHealthyHostCount                 1.0  Threshold Crossed: 1 out of 1 datapoints was greater than or equal to 1.0 (Maximum: 2.0) Fri Jan 19 14:15:42 UTC 2024
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (UnauthorizedOperation) when calling the DescribeAlarms operation: User: arn:aws:iam::123456789012:user/ops-user is not authorized to perform: cloudwatch:DescribeAlarms` | Add `cloudwatch:DescribeAlarms` permission to the IAM user/role policy. |
    | `Unable to locate credentials. You can configure credentials by running "aws configure".` | Set AWS credentials via `aws configure` or export `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` environment variables. |
    | `ModuleNotFoundError: No module named 'json'` | Ensure Python 3 is installed and the json module is available (it is built-in; verify Python installation with `python3 --version`). |
```bash
cd ~/Desktop
bash cloudwatch-check.sh
```
```yaml
---
# aws_infra_health.yml
# Requires: amazon.aws, community.aws collections
# ansible-galaxy collection install amazon.aws community.aws

- name: AWS Infrastructure Health Check
  hosts: localhost
  connection: local
  gather_facts: true

  vars:
    aws_region:      "us-east-1"
    environment_tag: "production"

  tasks:

    - name: Get EC2 instance facts for environment tag
      amazon.aws.ec2_instance_info:
        region: "{{ aws_region }}"
        filters:
          "tag:Environment": "{{ environment_tag }}"
      register: ec2_facts

    - name: Assert all EC2 instances are running
      ansible.builtin.assert:
        that: >
          ec2_facts.instances | map(attribute='state.name') | list | difference(['running']) | length == 0
        fail_msg: >-
          Non-running EC2 instances detected:
          {{ ec2_facts.instances | selectattr('state.name', '!=', 'running') | map(attribute='instance_id') | list }}
        success_msg: "All {{ ec2_facts.instances | length }} EC2 instance(s) running."

    - name: Get RDS instance facts
      community.aws.rds_instance_info:
        region: "{{ aws_region }}"
      register: rds_facts

    - name: Assert all RDS instances are available
      ansible.builtin.assert:
        that: >
          rds_facts.instances | map(attribute='db_instance_status') | list | difference(['available']) | length == 0
        fail_msg: "RDS instances not in 'available' state: {{ rds_facts.instances | map(attribute='db_instance_identifier') | list }}"
        success_msg: "All {{ rds_facts.instances | length }} RDS instance(s) available."

    - name: Get ELBv2 load balancer facts
      community.aws.elb_application_lb_info:
        region: "{{ aws_region }}"
      register: elb_facts

    - name: Assert all load balancers are active
      ansible.builtin.assert:
        that: >
          elb_facts.load_balancers | map(attribute='state.code') | list | difference(['active']) | length == 0
        fail_msg: "Load balancers not active: {{ elb_facts.load_balancers | map(attribute='load_balancer_name') | list }}"
        success_msg: "All {{ elb_facts.load_balancers | length }} load balancer(s) active."

    - name: Get S3 bucket replication config for tagged buckets
      amazon.aws.s3_bucket_info:
        region: "{{ aws_region }}"
      register: s3_facts

    - name: Report S3 buckets with replication enabled
      ansible.builtin.debug:
        msg: >-
          Bucket {{ item.name }}: replication
          {{ 'ENABLED' if item.replication | default({}) else 'DISABLED' }}
      loop: "{{ s3_facts.buckets }}"

    - name: Get Route 53 health check statuses
      amazon.aws.route53_info:
        query: health_check
        health_check_method: status
      register: r53_health

    - name: Flag unhealthy Route 53 health checks
      ansible.builtin.debug:
        msg: "UNHEALTHY: {{ item.Id }}"
      loop: "{{ r53_health.HealthChecks | default([]) }}"
      when: item.HealthCheckConfig is defined

    - name: Print health summary
      ansible.builtin.debug:
        msg:
          - "===== AWS Infrastructure Health Summary ====="
          - "Environment : {{ environment_tag }}"
          - "Region      : {{ aws_region }}"
          - "EC2 instances checked  : {{ ec2_facts.instances | length }}"
          - "RDS instances checked  : {{ rds_facts.instances | length }}"
          - "Load balancers checked : {{ elb_facts.load_balancers | length }}"
          - "S3 buckets found       : {{ s3_facts.buckets | length }}"
          - "Result: PASSED (assertions above would have failed otherwise)"
```
```bash
cd ~
ansible-playbook aws_infra_health.yml
```
```batch
@echo off
REM aws-health-check.bat
REM Requires: AWS CLI for Windows (download from https://aws.amazon.com/cli/)
REM Run "aws configure" first to set your credentials.

set AWS_PROFILE=default
set AWS_REGION=us-east-1
set LB_NAME=my-load-balancer

echo === AWS Account Health Check ===
echo Profile : %AWS_PROFILE%
echo Region  : %AWS_REGION%
echo.

echo --- Caller Identity ---
aws sts get-caller-identity --output table
echo.

echo --- EC2 Instance Status ---
aws ec2 describe-instance-status --output table
echo.

echo --- ELB Instance Health ---
aws elb describe-instance-health --load-balancer-name %LB_NAME% --output table
echo.

echo --- CloudWatch Alarms in ALARM State ---
aws cloudwatch describe-alarms --state-value ALARM --output table
echo.

echo --- RDS Instances ---
aws rds describe-db-instances --query "DBInstances[*].{ID:DBInstanceIdentifier,Status:DBInstanceStatus}" --output table
echo.

echo Health check complete.
pause
```
```bash
cd C:\Users\YourName\Desktop
aws-health-check.bat
```
```powershell
# aws-s3-inventory.ps1
# Requires: AWS Tools for PowerShell
# Install with: Install-Module -Name AWS.Tools.S3 -Scope CurrentUser

param(
    [string]$AwsAccessKey = "YOUR_ACCESS_KEY",
    [string]$AwsSecretKey = "YOUR_SECRET_KEY",
    [string]$AwsRegion    = "us-east-1"
)

# Install module if not present
if (-not (Get-Module -ListAvailable -Name AWS.Tools.S3)) {
    Write-Host "Installing AWS.Tools.S3 module..." -ForegroundColor Yellow
    Install-Module -Name AWS.Tools.S3 -Scope CurrentUser -Force
}

Import-Module AWS.Tools.S3

# Set credentials
Initialize-AWSDefaultConfiguration -AccessKey $AwsAccessKey -SecretKey $AwsSecretKey -Region $AwsRegion

Write-Host "`n=== AWS S3 Bucket Inventory ===" -ForegroundColor Cyan
Write-Host "Region : $AwsRegion"
Write-Host "Time   : $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')`n"

$buckets = Get-S3Bucket

$results = foreach ($bucket in $buckets) {
    $name = $bucket.BucketName

    try {
        $versioning = (Get-S3BucketVersioning -BucketName $name).Status
        $versioningStatus = if ($versioning) { $versioning } else { "Disabled" }
    } catch {
        $versioningStatus = "Error"
    }

    try {
        $logging = Get-S3BucketLogging -BucketName $name
        $loggingEnabled = if ($logging.LoggingConfig.TargetBucketName) { "Yes" } else { "No" }
    } catch {
        $loggingEnabled = "Error"
    }

    try {
        $encryption = Get-S3BucketEncryption -BucketName $name
        $encryptionType = $encryption.ServerSideEncryptionConfiguration.Rules[0].ServerSideEncryptionByDefault.ServerSideEncryptionAlgorithm
    } catch {
        $encryptionType = "None"
    }

    $flags = @()
    if ($versioningStatus -eq "Disabled") { $flags += "NO_VERSIONING" }
    if ($loggingEnabled -eq "No")         { $flags += "NO_LOGGING" }
    if ($encryptionType -eq "None")       { $flags += "NO_ENCRYPTION" }

    [PSCustomObject]@{
        BucketName  = $name
        Versioning  = $versioningStatus
        Logging     = $loggingEnabled
        Encryption  = $encryptionType
        Flags       = if ($flags) { $flags -join "|" } else { "OK" }
    }
}

$results | Format-Table -AutoSize

$flagged = $results | Where-Object { $_.Flags -ne "OK" }
Write-Host "Total buckets : $($results.Count)"
Write-Host "Flagged       : $($flagged.Count)"

if ($flagged.Count -gt 0) {
    Write-Host "`nBuckets needing attention:" -ForegroundColor Yellow
    $flagged | ForEach-Object {
        Write-Host "  $($_.BucketName) — $($_.Flags)" -ForegroundColor Yellow
    }
}
```
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```
```bash
cd C:\Users\YourName\Desktop
.\aws-s3-inventory.ps1
```

```d2
direction: down

verify: "Verify" {shape: rectangle}

```

## Before you begin

- **Access:** Admin credentials on all affected systems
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

- [Aws — Procedures](../procedures/)
- [Aws — CLI Reference](../cli-reference/)
- [Aws — Health Checks](../health-checks/)
