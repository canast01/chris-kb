---
tags:
  - ai
  - aws
  - cloud
description: "Amazon Bedrock no longer has access requests for most models: what the first call needs, how to limit models, and how to fix AccessDeniedException."
---
# Bedrock Model Access

<div class="kb-summary">
Which models may your account use, and why does a call fail?

*Applies to: Amazon Bedrock, commercial AWS Regions*
</div>

!!! note "The old way is gone"
    Since October 2025 you no longer request access on a *Model access* page. Most models switch themselves on **with the first call**. Only AWS GovCloud (US) still has the page.

## Before you begin

You need the AWS CLI and a role that may use Bedrock.

## What the first call needs

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "First call\nof a model"
b: "Sold through\nAWS Marketplace?"
c: "Role also needs\nMarketplace rights, once"
d: "Role needs\nbedrock:InvokeModel"
e: "Works for everyone\nwith the right to call"
a -> b
b -> c: "yes"
b -> d: "no"
c -> d
d -> e
```

1. **An administrator calls the model once**, for example in the Bedrock playground. The background setup can take up to 15 minutes.
2. **Anthropic models older than Claude Opus 4.7** also need a short form about your use, once for each account. If the management account of your organization sends it, it counts for all accounts.
3. After that, applications only need the right to call the model.

**A trap:** in the first 15 minutes a call may work and then fail. Test again later.

## Look and test

```bash
# models in this Region (only reads)
aws bedrock list-foundation-models --region <region> \
  --query 'modelSummaries[].[modelId,providerName,modelLifecycle.status]' --output table

# one small test. This costs a little
aws bedrock-runtime converse --region <region> --model-id <model-id> \
  --messages '[{"role":"user","content":[{"text":"Say OK"}]}]' \
  --inference-config maxTokens=10
```

`LEGACY` in the list means: AWS will remove this model. Plan the change.

## Allow only some models

Because models switch themselves on, **limit them with rights**. This policy allows one model:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
    "Resource": "arn:aws:bedrock:<region>::foundation-model/<model-id>"
  }]
}
```

For the whole organization use a service control policy. If you call a model through an *inference profile*, the policy must allow the profile **and** the model in each Region behind it.

## A call fails

| Message | Check |
|---|---|
| `AccessDeniedException` | Rights to call, first call with Marketplace rights, form for Anthropic, service control policy |
| "on-demand throughput isn't supported" | This model needs an **inference profile** instead of the model ID |
| `ThrottlingException` | Too many calls: wait longer between tries, or ask for a higher quota |
| Model not found | Is the model offered in this Region? |

## How to pay

| | Good for |
|---|---|
| **On-demand** | Normal start: pay for what you use |
| Batch | Many requests that can wait |
| Provisioned Throughput | Steady high load. Paid by the hour, **also without use**. Not for every model |

Sources: [AWS: access to models](https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html), [AWS: automatic access, October 2025](https://aws.amazon.com/about-aws/whats-new/2025/10/amazon-bedrock-automatic-enablement-serverless-foundation-models), [AWS security blog](https://aws.amazon.com/blogs/security/simplified-amazon-bedrock-model-access)

## See also

- [Agents](../agents/index.md)
- [Knowledge bases](../knowledge-bases/index.md)
