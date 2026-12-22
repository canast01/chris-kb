---
tags:
  - aws
description: "AWS CLI for Lambda: look at a function, update the code, versions and aliases, triggers, layers, concurrency, URLs and logs."
---
# Lambda with the AWS CLI

<div class="kb-summary">
Publish a version before each change, and let an alias point to it. Then you can go back to the old version in one second.

*Applies to: AWS CLI v2 · AWS Lambda*
</div>

```d2
direction: right

c: "Caller"
a: "Alias prod"
v7: "Version 7\nold"
v8: "Version 8\nnew"

c -> a
a -> v7: "90 %"
a -> v8: "10 %, then 100 %"
```

## Look

```bash
aws lambda list-functions --query 'Functions[].[FunctionName,Runtime,MemorySize,Timeout,LastModified]' --output table
aws lambda get-function-configuration --function-name <function> --query '[State,LastUpdateStatus,Timeout,MemorySize,Role]'
aws lambda get-policy --function-name <function> --query Policy --output text | jq .      # who may call it?
```

`get-function-configuration` without `--query` also shows the environment variables. If there are passwords in them, move them to [Secrets Manager](../../security/secrets-manager/index.md).

## Update the code

```bash
aws lambda update-function-code --function-name <function> --zip-file fileb://function.zip
aws lambda wait function-updated-v2 --function-name <function>
```

## Versions and aliases

```bash
aws lambda publish-version --function-name <function> --query Version --output text
aws lambda create-alias --function-name <function> --name prod --function-version 7

# Give 10 % of the calls to the new version
aws lambda update-alias --function-name <function> --name prod --function-version 7 --routing-config '{"AdditionalVersionWeights":{"8":0.1}}'

# Everything to the new one
aws lambda update-alias --function-name <function> --name prod --function-version 8 --routing-config '{"AdditionalVersionWeights":{}}'
```

To go back, set `--function-version 7` again. The callers have to use the alias, not the function without a version.

## Triggers

```bash
aws lambda list-event-source-mappings --function-name <function> --query 'EventSourceMappings[].[UUID,State,EventSourceArn,LastProcessingResult]' --output table
aws lambda create-event-source-mapping --function-name <function>:prod --event-source-arn <sqs-arn> --batch-size 10 \
  --function-response-types ReportBatchItemFailures

# Pause and go on
aws lambda update-event-source-mapping --uuid <uuid> --no-enabled
aws lambda update-event-source-mapping --uuid <uuid> --enabled
```

For SQS, the visibility timeout of the queue should be at least six times the timeout of the function. Otherwise messages are processed twice.

## Layers

```bash
aws lambda publish-layer-version --layer-name <layer> --zip-file fileb://layer.zip --compatible-runtimes python3.13 --query LayerVersionArn --output text
aws lambda update-function-configuration --function-name <function> --layers <layer-arn-with-version>
```

`--layers` replaces the **whole** list. Name all layers that the function needs.

## Concurrency

```bash
aws lambda get-account-settings --query 'AccountLimit.[ConcurrentExecutions,UnreservedConcurrentExecutions]'
aws lambda put-function-concurrency --function-name <function> --reserved-concurrent-executions 50
```

The number is a guarantee **and** a limit. `0` stops the function completely, which is useful in an emergency. `delete-function-concurrency` removes it again.

## Function URL

```bash
aws lambda create-function-url-config --function-name <function> --auth-type AWS_IAM
aws lambda list-function-url-configs --function-name <function> --query 'FunctionUrlConfigs[].[FunctionUrl,AuthType]'
```

With `--auth-type NONE`, everybody on the internet can call the function. Then the code has to check the caller itself.

## Logs

```bash
aws logs tail /aws/lambda/<function> --since 30m --follow
aws logs tail /aws/lambda/<function> --since 1d --filter-pattern '"<request-id>"'
```

## Errors

| Message | Meaning |
|---|---|
| `ResourceConflictException` | A change is still running. Use the `wait` command |
| `InvalidParameterValueException` with the runtime | The runtime is no longer supported |
| `Invalid base64` with `invoke` | Add `--cli-binary-format raw-in-base64-out` |
| `CodeStorageExceededException` | Too many old versions in the Region. Delete those that no alias uses |

## Sources

- [aws lambda](https://docs.aws.amazon.com/cli/latest/reference/lambda/)
- [Aliases](https://docs.aws.amazon.com/lambda/latest/dg/configuration-aliases.html)
- [SQS and Lambda](https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html)

## See also

- [Lambda](../../compute/lambda/index.md)
- [Upgrade a runtime](../../operations/install-upgrade/index.md#lambda)
