---
tags:
  - ai
  - certifications
description: "AI model concepts for exams: tokens, embeddings, attention, RAG against fine-tuning, and what temperature and top-p do."
---
# AI Model Concepts

<div class="kb-summary">
How language models work, as far as an exam asks for it.

*Applies to: AI certifications, checked on 2026-12-31*
</div>

## From question to answer

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
t: "Text"
k: "Tokens\npieces of words"
e: "Embeddings\nnumbers with meaning"
a: "Attention layers\nwhat belongs together?"
n: "Next token"
t -> k -> e -> a -> n
n -> a: "again, until\nthe answer is done"
```

| Word | Meaning |
|---|---|
| Token | A piece of a word. In English, 100 tokens are about 75 words |
| Context window | How many tokens fit into one request, mostly question **and** answer together |
| Embedding | A list of numbers. Texts with a similar meaning have similar numbers |
| Attention | Each token looks at the others to understand the context |
| Parameters or weights | What the model learned in training |
| Inference | Using the finished model |
| Hallucination | A wrong answer that sounds right |

Sizes of context windows change with every model. Look at the page of the model instead of learning numbers.

## Three kinds of transformer

| Kind | Reads | Good for | Example |
|---|---|---|---|
| Encoder only | The whole text at once | Sorting, searching | BERT |
| Decoder only | Only what came before | Writing | GPT, Claude, Llama |
| Both | Whole text in, new text out | Translating | T5 |

**The formula:** `softmax(QKᵀ / √d_k) V`. Dividing by `√d_k` keeps the numbers small. Otherwise softmax gets too sharp, and training stops making progress.

## Prompt, RAG or fine-tuning?

| You need | Use |
|---|---|
| A quick result, a clear task | A better prompt, with examples |
| Answers from your documents, which change often | **RAG** |
| A fixed style, format or special task | **Fine-tuning** |
| A model for a completely new field | Continued training, very expensive |

Fine-tuning is **not** the way to add new facts every week. RAG gives fewer wrong answers, but not zero.

**RAG in order:** split documents, make embeddings, store them. Then for each question: make an embedding, find similar pieces, add them to the prompt, write the answer.

## Settings

| Setting | Effect |
|---|---|
| Temperature | Low: nearly the same answer each time. High: more variety |
| Top-p | Only the most likely tokens that together reach this share |
| Top-k | Only the k most likely tokens |
| Max tokens | The answer stops there, even in the middle of a sentence |
| Stop sequence | The answer stops at this text |

Change temperature **or** top-p, not both. The allowed range differs, and some reasoning models don't accept these settings at all.

Sources: [Attention Is All You Need](https://arxiv.org/abs/1706.03762), [AWS: inference parameters](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-parameters.html), [exam guide AIF-C01](https://docs.aws.amazon.com/aws-certification/latest/ai-practitioner-01/ai-practitioner-01.html).
