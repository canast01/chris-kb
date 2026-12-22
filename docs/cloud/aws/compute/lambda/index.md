---
tags:
  - aws
description: "AWS Lambda: current limits, daily checks, timeouts, throttling, access errors, lost events, and how to plan for the end of a runtime."
---
# AWS Lambda

<div class="kb-summary">
Lambda runs your code when something happens, without a server to manage. In operations, watch four things: errors, duration, throttles, and runtimes that are about to end.

*Applies to: AWS Lambda · AWS CLI v2 · Limits checked in December 2026*
</div>

```d2
direction: right

s: "API or load balancer"
e: "S3, SNS, EventBridge"
q: "SQS, Kinesis"
l: "Lambda function"
r: "Execution role"
log: "CloudWatch Logs"
d: "Failed events\nqueue"

s -> l: "waits for the answer"
e -> l: "doesn't wait"
q -> l: "Lambda reads"
r -> l: "rights"
l -> log
l -> d: "after the last retry"
```

## Limits

| Limit | Value |
|---|---|
| Time per run | 30 minutes (older articles still say 15) |
| Memory | 128 MB to 10,240 MB. More memory also gives more processor |
| Runs at the same time | 1,000 per account and Region at first. New accounts have less |
| Request and response | 6 MB, or 1 MB if the caller doesn't wait |
| ZIP package | 250 MB unpacked |
| Container image | 10 GB |
| `/tmp` | 512 MB to 10,240 MB |

Behind an API Gateway or a load balancer, their own shorter timeouts apply.

## Daily check

```bash
# Errors of one function, per hour
aws cloudwatch get-metric-statistics --namespace AWS/Lambda --metric-name Errors \
  --dimensions Name=FunctionName,Value=<function> --statistics Sum --period 3600 \
  --start-time <start> --end-time <end> --query 'sort_by(Datapoints,&Timestamp)[].[Timestamp,Sum]' --output table

# Follow the log
aws logs tail /aws/lambda/<function> --since 1h --follow

# Settings
aws lambda get-function-configuration --function-name <function> \
  --query '[Runtime,MemorySize,Timeout,LastModified,State,LastUpdateStatus]'
```

Set alarms for `Errors`, `Throttles`, `Duration` close to the timeout, and `IteratorAge` for streams.

## Problems

| Message | Cause and solution |
|---|---|
| `Task timed out after … seconds` | Something doesn't answer. In a VPC, the way to the internet is often missing: a [NAT gateway](../../networking/nat-gateway/index.md) or [VPC endpoint](../../networking/vpc-endpoints/index.md) is needed |
| `Runtime exited with error: signal: killed` | Not enough memory. Compare `Max Memory Used` with `Memory Size` in the log |
| `TooManyRequestsException`, `Rate Exceeded` | Too many runs at the same time. See below |
| `AccessDeniedException` in the log | The **execution role** lacks a right |
| The function isn't started at all | The **resource policy** doesn't allow the caller: `aws lambda get-policy --function-name <function>` |
| `Unable to import module` | A library is missing in the package, or was built for another processor type |
| The first run is slow | Cold start. Smaller package, more memory, or provisioned concurrency |

## Runs at the same time

All functions in a Region share one limit. One busy function can block all others.

```bash
aws lambda get-account-settings --query 'AccountLimit.[ConcurrentExecutions,UnreservedConcurrentExecutions]'

# Keep 50 for this function, and never allow it more than 50
aws lambda put-function-concurrency --function-name <function> --reserved-concurrent-executions 50
```

The value `0` stops a function immediately. That's useful in an emergency, for example when it calls itself in an endless loop.

## Don't lose events

If the caller doesn't wait, Lambda tries a failed event twice more and then **throws it away**. Set a destination for failures:

```bash
aws lambda put-function-event-invoke-config --function-name <function> \
  --maximum-retry-attempts 2 --destination-config '{"OnFailure":{"Destination":"<sqs-queue-arn>"}}'
```

The same event can arrive twice. The code has to handle this, for example by remembering the ID of an order.

## End of a runtime

After the end date, there are no more security fixes. Later, you can't create or change such functions either. Find them all:

```bash
aws lambda list-functions --query 'sort_by(Functions,&Runtime)[].[Runtime,FunctionName,LastModified]' --output table
```

| Ends in 2027 | Date | Change to |
|---|---|---|
| Ruby 3.3 | 31 March | `ruby3.4` or `ruby4.0` |
| Node.js 22 | 30 May | `nodejs24.x` |
| Python 3.11 | 30 June | `python3.14` |
| Java 8, 11, 17 on Amazon Linux 2 | 30 June | The same version with `.al2023`, or `java25` |

Dates can change. The [official table](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html) is always right. Run it in every Region that you use.

## Safe releases

Publish a version and let an alias such as `live` point to it. To go back, point the alias to the old version:

```bash
aws lambda publish-version --function-name <function>
aws lambda update-alias --function-name <function> --name live --function-version <old-version>
```

Don't put passwords into environment variables. Use [Secrets Manager](../../security/secrets-manager/index.md).

## Sources

- [Lambda quotas](https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html)
- [Lambda runtimes](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html)
- [Asynchronous calls](https://docs.aws.amazon.com/lambda/latest/dg/invocation-async.html)

## See also

- [Lambda commands](../../cli-reference/lambda/index.md)
- [EventBridge](../../monitoring/eventbridge/index.md)
