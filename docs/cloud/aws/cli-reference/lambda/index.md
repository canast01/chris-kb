---
tags:
  - aws
description: "Lambda reference covering Environment Variables, Event Source Mappings (SQS / Kinesis triggers), Layers, Versions and Aliases, Concurrency and 2 more..."
---
# Lambda

<div class="kb-summary">
Lambda reference covering Environment Variables, Event Source Mappings (SQS / Kinesis triggers), Layers, Versions and Aliases, Concurrency and 2 more sections.

*Applies to: AWS*
</div>

```d2
direction: down

event_source_mappings_sqs_kinesis_tr: "Event Source Mappings (SQS / Kinesis triggers)" {shape: rectangle}
layers_node: "Layers" {shape: rectangle}
versions_and_aliases: "Versions and Aliases" {shape: rectangle}
concurrency: "Concurrency" {shape: rectangle}
function_urls: "Function URLs" {shape: rectangle}
logs: "Logs" {shape: rectangle}

event_source_mappings_sqs_kinesis_tr -> layers_node: uses
layers_node -> versions_and_aliases: uses
versions_and_aliases -> concurrency: uses
concurrency -> function_urls: uses
function_urls -> logs: uses
```

## Event Source Mappings (SQS / Kinesis triggers)

```bash
# List all event source mappings for a function
aws lambda list-event-source-mappings --function-name <name>

# Create an SQS trigger
aws lambda create-event-source-mapping \
  --function-name <name> \
  --event-source-arn arn:aws:sqs:<region>:<account_id>:<queue-name> \
  --batch-size 10 \
  --enabled

# Create a Kinesis trigger
aws lambda create-event-source-mapping \
  --function-name <name> \
  --event-source-arn arn:aws:kinesis:<region>:<account_id>:stream/<stream-name> \
  --batch-size 100 \
  --starting-position LATEST

# Disable / enable an existing mapping
aws lambda update-event-source-mapping \
  --uuid <mapping-uuid> \
  --enabled     # use --no-enabled to disable

# Delete a mapping
aws lambda delete-event-source-mapping --uuid <mapping-uuid>
```

## Layers

```bash
# List available layers (latest version of each)
aws lambda list-layers

# List versions of a specific layer
aws lambda list-layer-versions --layer-name <layer-name>

# Publish a new layer version from a zip
aws lambda publish-layer-version \
  --layer-name <layer-name> \
  --description "My runtime deps" \
  --zip-file fileb://layer.zip \
  --compatible-runtimes python3.12

# Grant another account permission to use a layer version
aws lambda add-layer-version-permission \
  --layer-name <layer-name> \
  --version-number <version> \
  --statement-id AllowAccount123 \
  --action lambda:GetLayerVersion \
  --principal <account_id>

# Attach a layer to a function
aws lambda update-function-configuration \
  --function-name <name> \
  --layers arn:aws:lambda:<region>:<account_id>:layer:<layer-name>:<version>
```

## Versions and Aliases

```bash
# Publish the current $LATEST code as a numbered version
aws lambda publish-version --function-name <name>

# List all published versions
aws lambda list-versions-by-function --function-name <name>

# Create an alias pointing to a specific version
aws lambda create-alias \
  --function-name <name> \
  --name prod \
  --function-version 7

# Shift alias traffic between two versions (weighted routing)
aws lambda update-alias \
  --function-name <name> \
  --name prod \
  --function-version 8 \
  --routing-config AdditionalVersionWeights={"7"=0.1}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (ResourceConflictException) when calling the CreateAlias operation: Cannot create Alias for this function. The Alias prod already exists.` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

## Concurrency

```bash
# Set reserved concurrency (hard cap; 0 throttles all invocations)
aws lambda put-function-concurrency \
  --function-name <name> \
  --reserved-concurrent-executions 100

# Configure provisioned concurrency for an alias or version
aws lambda put-provisioned-concurrency-config \
  --function-name <name> \
  --qualifier prod \
  --provisioned-concurrent-executions 10

# Remove reserved concurrency
aws lambda delete-function-concurrency --function-name <name>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (ResourceNotFoundException) when calling the PutFunctionConcurrency operation: The resource you requested does not exist.` | Verify the function name exists in the current AWS region using `aws lambda list-functions`. |

## Function URLs

```bash
# Create a public function URL (no auth)
aws lambda create-function-url-config \
  --function-name <name> \
  --auth-type NONE

# Create a function URL restricted to IAM sigv4
aws lambda create-function-url-config \
  --function-name <name> \
  --auth-type AWS_IAM

# Get the URL for an existing config
aws lambda get-function-url-config --function-name <name>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (ResourceConflictException) when calling the CreateFunctionUrlConfig operation: The resource already exists.` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

## Logs

```bash
# Stream live logs
aws logs tail /aws/lambda/<function_name> --follow

# Filter recent log events by pattern (last 30 minutes)
aws logs filter-log-events \
  --log-group-name /aws/lambda/<function_name> \
  --start-time $(date -d '-30 minutes' +%s000) \
  --filter-pattern "ERROR"

# Filter logs for a specific request ID
aws logs filter-log-events \
  --log-group-name /aws/lambda/<function_name> \
  --filter-pattern "<request_id>"
```

## See also

- [AWS CLI Reference](../index.md)
- [AWS Compute](../../compute/index.md)
