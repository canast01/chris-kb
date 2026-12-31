---
tags:
  - ai
  - certifications
  - security
description: "AI security and responsible AI for exams: attacks on language models, privacy, bias, the eight AWS dimensions and the EU AI Act dates."
---
# AI Security and Responsible AI

<div class="kb-summary">
Attacks on AI, privacy, fairness and the rules, as exams ask for them.

*Applies to: AI certifications, checked on 2026-12-31*
</div>

## Before you begin

This page is for learning. For real systems, read the [Bedrock](../../../cloud/ai/aws-bedrock/index.md) and [Azure OpenAI](../../../cloud/ai/azure-openai/index.md) pages too.

## Where attacks happen

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
t: "Training data\npoisoned data"
m: "Model\ncopied or stolen"
i: "Input\nprompt injection"
o: "Output\nsecrets, wrong facts"
a: "Tools and agents\ntoo many rights"
t -> m
i -> m -> o
m -> a
```

| Attack | What happens | What helps |
|---|---|---|
| Prompt injection | Text in the input gives the model new orders | Few rights for the model, filters, a person approves actions |
| **Indirect** prompt injection | The orders are hidden in a web page, email or document | Treat everything from outside as data, never as an order |
| Jailbreak | Tricks around the safety rules | Guardrails, tests |
| Data poisoning | Bad data in training or in RAG documents | Know the source, control who can write |
| Model theft | Copied through very many questions | Limits and monitoring |
| Leaking data | Personal data or secrets in the answer | Remove it before, filter after |

**No filter stops prompt injection completely.** The strongest protection is that the model can't do much damage.

## Private data

1. Send only what the task needs.
2. Remove names and numbers before training and before RAG.
3. Check in the contract who can read prompts, and how long they are kept.
4. In RAG, users may only find documents that they may open.

On AWS: **Macie** finds personal data in S3, **Guardrails** hides it in prompts and answers, **PrivateLink** avoids the internet.

## Responsible AI

AWS names **eight** dimensions: fairness, explainability, privacy and security, safety, controllability, veracity and robustness, governance, transparency.

| Bias from | Example | What helps |
|---|---|---|
| History | Old decisions were unfair | Look at the data first |
| Selection | One group is missing | More data for this group |
| Measuring | The number doesn't show what you mean | Choose another number |
| One result for all | Good on average, bad for one group | Test each group |

## Rules and standards

| Name | What it is |
|---|---|
| EU AI Act | Law, by level of risk: forbidden, high, transparency, minimal |
| NIST AI RMF | Voluntary: Govern, Map, Measure, Manage |
| ISO/IEC 42001 | Standard for managing AI. You can be certified |

**Dates of the EU AI Act:**

| From | What applies |
|---|---|
| February 2, 2025 | Forbidden uses, AI knowledge for staff |
| August 2, 2025 | Rules for general-purpose models |
| August 2, 2026 | Most other rules |
| **December 2, 2027** | High-risk systems from Annex III, such as hiring, schools and critical infrastructure. It was August 2026 before |

This is not legal advice.

## See also

- [Model Concepts](../model-concepts/index.md)
- [Practice Notes](../practice-notes/index.md)
- [Azure OpenAI: model access](../../../cloud/ai/azure-openai/model-access/index.md)

Sources: [OWASP Top 10 for LLMs](https://genai.owasp.org/llm-top-10/), [AWS responsible AI](https://aws.amazon.com/ai/responsible-ai/), [AI Act dates](https://artificialintelligenceact.eu/implementation-timeline/), [NIST](https://www.nist.gov/itl/ai-risk-management-framework).
