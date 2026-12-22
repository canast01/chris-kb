---
tags:
  - aws
  - troubleshooting
search:
  boost: 1.5
description: "Diagnose AWS problems step by step with the CLI: changes and errors in CloudTrail, network path, rights, EC2, RDS, Lambda and EKS."
---
# AWS: Diagnostics

<div class="kb-summary">
Work through the steps from the top. All commands on this page only read, except the two that are marked.

*Applies to: AWS CLI v2 · Amazon EKS*
</div>

```d2
direction: right

a: "1. Where am I?"
b: "2. What was changed?"
c: "3. Network"
d: "4. Rights"
e: "5. The service itself"
f: "Cause"

a -> b -> c -> d -> e -> f
```

## Before you begin

You need the exact message, the name of the resource, the account, the Region, and the time when it began.

Set the time once. All commands below use it:

```bash
# Linux
START=$(date -u -d '2 hours ago' +%FT%TZ)
# macOS
START=$(date -u -v-2H +%FT%TZ)

NOW=$(date -u +%FT%TZ)
```

## Step 1: Right account, right Region

```bash
aws sts get-caller-identity
aws configure list
```

## Step 2: Changes and errors

```bash
# Everything that changed something
aws cloudtrail lookup-events --start-time $START --lookup-attributes AttributeKey=ReadOnly,AttributeValue=false \
  --query 'Events[].[EventTime,Username,EventName,Resources[0].ResourceName]' --output table

# Only calls with an error
aws cloudtrail lookup-events --start-time $START --max-items 500 --query 'Events[].CloudTrailEvent' --output json |
  jq -r '.[] | fromjson | select(.errorCode) | [.eventTime,.eventName,.errorCode,.userIdentity.arn] | @tsv'
```

The error is inside the text of the event, so a filter on `ErrorCode` in `--query` always shows nothing. CloudTrail can be about 5 minutes late.

## Step 3: Network

1. [Test the whole path](../../cli-reference/vpc/index.md#test-the-whole-path) with Reachability Analyzer. It names the part that blocks.
2. Look for `REJECT` in the flow logs:

```bash
aws logs filter-log-events --log-group-name <flow-log-group> --start-time $(( ($(date +%s) - 3600) * 1000 )) \
  --filter-pattern '[version, account, eni, source, destination, srcport, destport, protocol, packets, bytes, start, end, action=REJECT, status]' \
  --max-items 50 --query 'events[].message' --output text
```

The pattern fits the default format of flow logs. More on [VPC Flow Logs](../../networking/vpc-flow-logs/index.md).

## Step 4: Rights

```bash
aws iam simulate-principal-policy --policy-source-arn <role-arn> --action-names s3:PutObject \
  --resource-arns 'arn:aws:s3:::<bucket>/test' --query 'EvaluationResults[].[EvalActionName,EvalDecision]' --output table
```

`implicitDeny` means that a right is missing. `explicitDeny` means that a policy forbids it. The simulator doesn't see everything, for example not the policies of all resources. The message itself is more reliable. See [Access Denied](../../identity/iam-policies/index.md#access-denied).

## Step 5: EC2

```bash
aws ec2 describe-instance-status --instance-ids <instance-id> --include-all-instances \
  --query 'InstanceStatuses[].[InstanceState.Name,SystemStatus.Status,InstanceStatus.Status]'
aws ec2 get-console-output --instance-id <instance-id> --latest --output text | tail -50
aws ssm start-session --target <instance-id>
```

## Step 5: RDS

```bash
aws rds describe-db-instances --db-instance-identifier <name> \
  --query 'DBInstances[].[DBInstanceStatus,Endpoint.Address,MultiAZ,AllocatedStorage,PendingModifiedValues]'
aws rds describe-events --source-type db-instance --source-identifier <name> --duration 1440 --query 'Events[].[Date,Message]' --output table

for M in CPUUtilization DatabaseConnections FreeStorageSpace FreeableMemory; do
  echo "$M: $(aws cloudwatch get-metric-statistics --namespace AWS/RDS --metric-name $M --dimensions Name=DBInstanceIdentifier,Value=<name> \
    --start-time $START --end-time $NOW --period 300 --statistics Average --query 'sort_by(Datapoints,&Timestamp)[-1].Average' --output text)"
done
```

The two values for storage and memory are in bytes.

## Step 5: Lambda

```bash
aws logs tail /aws/lambda/<function> --since 1h --filter-pattern '?ERROR ?"Task timed out" ?Exception'
aws lambda get-function-configuration --function-name <function> --query '[Timeout,MemorySize,LastModified,VpcConfig.SubnetIds]'
```

**This one runs the function for real**, with all effects, such as orders or mails. Only use it with a test event that the team knows:

```bash
aws lambda invoke --function-name <function> --cli-binary-format raw-in-base64-out --payload file://test.json --log-type Tail \
  --query LogResult --output text answer.json | base64 -d
```

## Step 5: EKS

```bash
aws eks describe-cluster --name <cluster> --query 'cluster.[status,version,health.issues]'
aws eks list-nodegroups --cluster-name <cluster>
kubectl get nodes -o wide
kubectl get pods -A | grep -vE 'Running|Completed'
kubectl get events -A --sort-by=.lastTimestamp | tail -30
```

`Unauthorized` from `kubectl` means that your role has no access entry: `aws eks list-access-entries --cluster-name <cluster>`.

## Where are the logs?

| Source | Place |
|---|---|
| API calls | CloudTrail |
| Lambda | `/aws/lambda/<function>` |
| RDS | `/aws/rds/instance/<name>/…`, only if the export is on |
| EKS control plane | `/aws/eks/<cluster>/cluster`, only if it's on |
| Load balancer | S3, only if it's on |
| Servers | CloudWatch agent, only if it's installed |

Turn these on **before** you need them.

## Verify resolution

- The command that failed before works now.
- No new errors in step 2 since the change.
- Metrics are back to normal.

## Sources

- [CloudTrail lookup](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-cli.html)
- [Reachability Analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html)
- [EKS troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/troubleshooting.html)

## See also

- [Common problems](../common-issues/index.md)
- [Support case](../escalation/index.md)
