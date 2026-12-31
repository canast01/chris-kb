---
tags:
  - ai
  - certifications
description: "AI practice notes for the exam AWS AI Practitioner AIF-C01: domains, typical questions, traps, and words that are easy to mix up."
---
# AI Practice Notes

<div class="kb-summary">
Typical questions of the exam AWS AI Practitioner, and their traps.

*Applies to: AI certifications, checked on 2026-12-31*
</div>

## The exam AIF-C01

65 questions (15 of them don't count), 90 minutes, 700 of 1,000 points to pass.

| Domain | Share |
|---|---|
| 1. AI and machine learning basics | 20% |
| 2. Generative AI basics | 24% |
| 3. Using foundation models | 28% |
| 4. Responsible AI | 14% |
| 5. Security, compliance and governance | 14% |

You have about 80 seconds per question. A wrong answer costs nothing, so **answer everything**.

## Which AWS service?

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "What is the task?"
r: "Ready service\nComprehend, Rekognition,\nTextract, Transcribe"
b: "Bedrock"
s: "SageMaker AI"
q -> r: "one standard task"
q -> b: "text, chat, agents"
q -> s: "own model,\nown data"
```

| Task | Service |
|---|---|
| Mood or names in **text** | Comprehend |
| Text and tables from **scans** | Textract |
| Objects in **pictures** | Rekognition |
| Speech to text, text to speech | Transcribe, Polly |
| Chatbot with fixed steps | Lex |
| Call a model such as Claude | Bedrock |
| Answers from your documents | Bedrock Knowledge Bases |
| Block bad content | Bedrock Guardrails |
| Find bias, explain a result | SageMaker Clarify |

## Traps

- **New facts every week:** RAG, not fine-tuning.
- **"RAG stops hallucinations":** wrong. There are fewer, but not zero.
- **"The biggest model is best":** wrong. A small one is often enough, faster and cheaper.
- **"Most cost-effective" and nobody is waiting:** batch, not real time.
- **Responsible AI** is more than security. Think of fairness and explaining results too.

## Don't mix up

| | |
|---|---|
| Training: the model learns | Inference: the model answers |
| Supervised: data with labels | Unsupervised: finds groups by itself |
| Overfitting: good in training, bad with new data | Underfitting: bad in both |
| Precision: how many hits were right | Recall: how many of the right ones were found |
| Hallucination: a wrong fact | Bias: unfair in one direction |
| Prompt: changes the input | Fine-tuning: changes the model |

Sources: [exam guide AIF-C01](https://docs.aws.amazon.com/aws-certification/latest/ai-practitioner-01/ai-practitioner-01.html), [exam page](https://aws.amazon.com/certification/certified-ai-practitioner/).
