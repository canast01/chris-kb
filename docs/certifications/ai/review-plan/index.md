---
tags:
  - ai
  - certifications
description: "AI certification review plan: six weeks to AWS AI Practitioner AIF-C01 with mostly free material, and the next exam after it."
---
# AI Certification Review Plan

<div class="kb-summary">
Six weeks to the exam AWS AI Practitioner (AIF-C01), mostly with free material.

*Applies to: AI certifications, checked on 2026-12-31*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "AWS AI Practitioner\nor Azure AI-901"
d: "Do you write code?"
p: "Azure AI-103 or\nAWS ML Engineer"
g: "Google Generative\nAI Leader"
e: "AWS Generative\nAI Developer"
a -> d
d -> p: "yes"
d -> g: "no"
p -> e
```

## Six weeks

| Week | Learn | You can explain |
|---|---|---|
| 1 | Machine learning basics | Training, inference, overfitting |
| 2 | [Language models](../model-concepts/index.md) | Tokens, embeddings, RAG |
| 3 | [AWS services](../practice-notes/index.md#which-aws-service) | Bedrock or SageMaker AI |
| 4 | [Responsible AI and security](../security/index.md) | Prompt injection, bias, the EU AI Act |
| 5 | Practice exam, then only the weak domains | Why each wrong answer is wrong |
| 6 | Second practice exam. 80%: go. Less: move it | |

You can move the exam twice, until 24 hours before.

## Material

| What | Price |
|---|---|
| [Exam guide](https://docs.aws.amazon.com/aws-certification/latest/ai-practitioner-01/ai-practitioner-01.html) | Free |
| AWS Skill Builder: plan for AIF-C01 | Partly free |
| [Hugging Face courses](https://huggingface.co/learn) | Free |
| [Practical Deep Learning](https://course.fast.ai/), more than the exam needs | Free |
| [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) | Free |
| Tutorials Dojo practice exams | Paid |

There is no "Hugging Face ML Engineer" exam. An older version of this page listed one by mistake.

Sources: [exam page](https://aws.amazon.com/certification/certified-ai-practitioner/), [rules](https://aws.amazon.com/certification/policies/before-testing/).
