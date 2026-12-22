---
tags:
  - aws
description: "AWS CLI for CloudFormation: change sets, find the real error, stacks that are stuck, drift, and protection of data."
---
# CloudFormation with the AWS CLI

<div class="kb-summary">
Always create a change set first and look for the word *Replacement*. It means that a resource is deleted and created again, with its data.

*Applies to: AWS CLI v2 · AWS CloudFormation*
</div>

```d2
direction: right

t: "Template"
v: "Check it"
c: "Change set\nwhat would happen?"
e: "Execute"
o: "UPDATE_COMPLETE"
r: "Rollback\nto the old state"

t -> v -> c -> e -> o
e -> r: "error"
```

## Deploy

```bash
aws cloudformation validate-template --template-body file://template.yaml --query Parameters
aws cloudformation deploy --stack-name shop --template-file template.yaml --no-execute-changeset

aws cloudformation list-change-sets --stack-name shop --query 'Summaries[].[ChangeSetName,ExecutionStatus]' --output table
aws cloudformation describe-change-set --stack-name shop --change-set-name <change-set> \
  --query 'Changes[].ResourceChange.[Action,LogicalResourceId,ResourceType,Replacement]' --output table

aws cloudformation execute-change-set --stack-name shop --change-set-name <change-set>
```

`Replacement: True` for a database or a volume means **stop**, and ask somebody. Templates with IAM roles need `--capabilities CAPABILITY_NAMED_IAM`.

`cfn-lint template.yaml` finds more mistakes than `validate-template`.

## Find the real error

The first error is the cause. The later ones (`Resource creation cancelled`) only follow from it:

```bash
aws cloudformation describe-stack-events --stack-name shop \
  --query 'reverse(StackEvents[?contains(ResourceStatus,`FAILED`)])[:5].[Timestamp,LogicalResourceId,ResourceStatusReason]' --output table
```

## Stuck

| Status | What to do |
|---|---|
| `…_IN_PROGRESS` for hours | Find the resource that waits. Often an ECS service that doesn't become healthy, or a custom resource without an answer |
| `UPDATE_IN_PROGRESS` | `cancel-update-stack` goes back to the old state |
| `UPDATE_ROLLBACK_FAILED` | Solve the cause, for example create a resource again that was deleted by hand. Then `continue-update-rollback` |
| `ROLLBACK_COMPLETE` after the first start | The stack can't be updated. Delete this empty stack, and create it again |
| `DELETE_FAILED` | The events show which resource is in the way, for example a bucket that isn't empty. Check whether its data is needed |

!!! warning "Skip resources only as the last way"
    `continue-update-rollback --resources-to-skip` lets the stack believe that everything is fine. After that, template and reality are different, and the next update can fail.

## Changed by hand?

```bash
D=$(aws cloudformation detect-stack-drift --stack-name shop --query StackDriftDetectionId --output text)
aws cloudformation describe-stack-drift-detection-status --stack-drift-detection-id "$D" --query '[DetectionStatus,StackDriftStatus]'
aws cloudformation describe-stack-resource-drifts --stack-name shop --stack-resource-drift-status-filters MODIFIED DELETED \
  --query 'StackResourceDrifts[].[LogicalResourceId,StackResourceDriftStatus]' --output table
```

## Protect data

In the template, for databases, buckets and volumes:

```yaml
  Database:
    Type: AWS::RDS::DBInstance
    DeletionPolicy: Snapshot
    UpdateReplacePolicy: Snapshot
```

And for the stack: `aws cloudformation update-termination-protection --stack-name shop --enable-termination-protection`.

Deleting a stack deletes its resources, except those with `Retain` or `Snapshot`. Look at the list with `list-stack-resources` before.

## Sources

- [Troubleshooting](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/troubleshooting.html)
- [Stuck stacks](https://repost.aws/knowledge-center/cloudformation-stack-stuck-progress)
- [Continue a rollback](https://aws.amazon.com/blogs/mt/recovering-aws-cloudformation-stacks-using-continueupdaterollback/)

## See also

- [AWS CLI](../index.md)
- [CloudTrail](../../monitoring/cloudtrail/index.md)
