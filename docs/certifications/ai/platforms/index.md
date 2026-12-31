---
tags:
  - ai
  - certifications
description: "AI platforms for exams: Amazon Bedrock, Azure OpenAI in Microsoft Foundry, Google and Hugging Face compared, with common traps."
---
# AI Platforms

<div class="kb-summary">
Four places to run AI models, and how the exams tell them apart.

*Applies to: AI certifications, checked on 2026-12-31*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Open models that\nyou run yourself?"
h: "Hugging Face"
z: "OpenAI models\non Azure?"
f: "Microsoft Foundry"
s: "AWS: train\nyour own model?"
m: "SageMaker AI"
r: "Amazon Bedrock:\nready models"
q -> h: "yes"
q -> z: "no"
z -> f: "yes"
z -> s: "no"
s -> m: "yes"
s -> r: "no"
```

## Side by side

| | Amazon Bedrock | Microsoft Foundry (Azure OpenAI) | Google Cloud | Hugging Face |
|---|---|---|---|---|
| Models | Many vendors | OpenAI and others | Gemini and others | Open models |
| Own documents | Knowledge Bases | Azure AI Search | Grounding, search | You build it |
| Private network | VPC endpoint | Private endpoint | Private access | Paid endpoints |
| Fixed capacity | Provisioned Throughput | Provisioned (PTU) | Provisioned Throughput | Own endpoint |

Google's documents now say **Agent Platform** or **Gemini platform** where they said Vertex AI. Older courses still use the old name.

## Amazon Bedrock

| Part | What it does |
|---|---|
| Knowledge Bases | RAG without your own code |
| Guardrails | Block topics, words and harmful text, hide personal data, check answers against the source |
| AgentCore | Runs agents. The older *Bedrock Agents* are closed to new customers since July 30, 2026 |
| Custom models | Fine-tuning for some models |

- No servers and no GPUs to manage.
- **Bedrock or SageMaker AI?** Use ready models: Bedrock. Build and train your own: SageMaker AI.

## Azure OpenAI

- The same models as at OpenAI, but with Azure sign-in, networks and contracts.
- **"The data never leaves the region" is only true for regional deployments.** *Global* can process it anywhere in the world, *Data Zone* inside the EU or the US. Stored data stays in your chosen geography.
- Models have an end date. [Plan the change](../../../cloud/ai/azure-openai/model-access/index.md).

## Hugging Face

| Part | For |
|---|---|
| Hub | Find models and data. **Read the licence first** |
| Inference Endpoints | Run a model for your application |
| Spaces | Show a demo |
| PEFT | Fine-tuning with little memory, for example LoRA |

## More

[Bedrock](../../../cloud/ai/aws-bedrock/index.md), [Azure OpenAI](../../../cloud/ai/azure-openai/index.md), [OpenAI](../../../cloud/ai/openai/index.md)

Sources: [Bedrock guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html), [Bedrock agents](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-classic-maintenance-mode.html), [Azure deployment types](https://learn.microsoft.com/en-us/azure/ai-foundry/foundry-models/concepts/deployment-types), [PEFT](https://huggingface.co/docs/peft/index).
