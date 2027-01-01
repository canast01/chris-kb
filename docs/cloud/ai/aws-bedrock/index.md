---
tags:
  - ai
  - aws
  - cloud
description: "Amazon Bedrock in short: call models from many makers through one AWS service, how to choose a model, sign in, pay and keep data private."
---
# AWS Bedrock

<div class="kb-summary">
Use AI models from many makers through one AWS service.

*Applies to: Amazon Bedrock*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="model-access/">
  <strong>Model Access</strong>
  <span>First call, rights, and errors when a call fails.</span>
</a>

<a class="kb-card" href="knowledge-bases/">
  <strong>Knowledge Bases</strong>
  <span>Answers from your own documents.</span>
</a>

<a class="kb-card" href="agents/">
  <strong>Agents</strong>
  <span>Closed to new customers. What to use instead.</span>
</a>

<a class="kb-card" href="monitoring/">
  <strong>Monitoring</strong>
  <span>Numbers, logs, alarms and cost.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Security</strong>
  <span>Rights, private network, keys and guardrails.</span>
</a>

</div>
```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Your application"
b: "Amazon Bedrock"
c: "Model"
d: "Your documents\n(knowledge base)"
a -> b: "question"
b -> c
d -> b: "if needed"
```

## A first call

**Converse** works the same way with nearly all chat models. So you can change the model without new code.

```python
import boto3

bedrock = boto3.client("bedrock-runtime", region_name="<region>")
answer = bedrock.converse(
    modelId="<model-id or inference-profile-id>",
    messages=[{"role": "user", "content": [{"text": "What is a VLAN? One sentence."}]}],
    inferenceConfig={"maxTokens": 200},
)
print(answer["output"]["message"]["content"][0]["text"])
print(answer["usage"])
```

## Choose a model

Models change often, so there is no list here. Look at the [current models](https://docs.aws.amazon.com/bedrock/latest/userguide/model-cards.html), and check:

- **Region:** is it offered where your data may be?
- **End date:** each model has one. After it, **calls fail**. In the *Legacy* time before, new customers can't start with it.
- **Quality and price:** test two or three with **your own** questions. Start with a small one.

Put the model ID in a **setting**, not in the code.

## Good to know

| | |
|---|---|
| Sign-in | IAM roles are best. There are also **API keys**: short ones for up to 12 hours, long ones only for trying out |
| Your data | The makers of the models can't see your questions and answers |
| Which Region | An *inference profile* may send a call to another Region: inside one geography, or worldwide with *global* |
| Access | Models switch themselves on with the first call. So **limit them with rights** |
| Cost | You pay for text in **and** out. Long documents in each question get expensive |

Sources: [life of a model](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle.html), [API keys](https://docs.aws.amazon.com/bedrock/latest/userguide/api-keys.html), [data protection](https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html), [Regions](https://docs.aws.amazon.com/bedrock/latest/userguide/cross-region-inference.html)
