---
tags:
  - cloud
  - ai
  - openai
description: "Prompt patterns for scripts: clear instructions, examples, fixed output, reasoning effort, and limits against prompt injection."
---
# OpenAI Prompt Patterns

<div class="kb-summary">
How to ask, so that a script can use the answer.

*Applies to: OpenAI API, checked on 2026-12-31*
</div>

!!! danger "gpt-4o and gpt-4.1 stop on 14 January 2027"
    `gpt-4o`, `gpt-4o-mini`, `gpt-4.1` and `gpt-4.1-mini` leave the OpenAI API on that day. Requests that name them will fail. OpenAI names **`gpt-6-luna`** as the replacement. [OpenAI's list](https://developers.openai.com/api/docs/deprecations). Azure has its own dates: version 2024-05-13 of `gpt-4o` ends on the same day, and the others in April 2027. [Microsoft's list](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
g: "Goal and rules"
e: "2 to 5 examples"
s: "Fixed output form"
t: "Test with\nreal cases"
g -> e -> s -> t
t -> g: "improve"
```

## Clear instructions

```python
r = client.responses.create(
    model="gpt-6-luna",
    instructions=(
        "You help infrastructure engineers.\n"
        "- Answer in at most 5 lines.\n"
        "- Say 'I don't know' if the text doesn't have the answer.\n"
        "- Warn before every command that changes something."
    ),
    input=question,
    store=False,
)
```

Say **what you want**, for whom, how long, and what to do when something is missing. The instructions are sent and paid for **with every request**.

## Examples

```python
r = client.responses.create(
    model="gpt-6-luna",
    instructions="Answer with one word: critical, warning or info.",
    input=[
        {"role": "user", "content": "Certificate ends in 45 days"},
        {"role": "assistant", "content": "warning"},
        {"role": "user", "content": "Backup finished at 03:00"},
        {"role": "assistant", "content": "info"},
        {"role": "user", "content": "Disk /var is 87% full"},
    ],
    store=False,
)
```

Also show a difficult case, and not only the easy ones.

## Fixed output

| You want | Use |
|---|---|
| Fields for a script | *Structured Outputs*, with your schema. [Example](../automation-use-cases/index.md#sort-tickets) |
| Any valid JSON | JSON mode. It **doesn't** check your fields |
| Text for people | An instruction |

OpenAI recommends Structured Outputs whenever possible.

## How much should it think?

```python
reasoning={"effort": "low"}
```

- `gpt-6-luna` knows `none`, `low`, `medium` (normal), `high`, `xhigh` and `max`. Other models know fewer
- More thinking costs more, and takes longer. Try `low` first for simple tasks
- "Think step by step" isn't needed when the model already thinks

## Temperature

`temperature` and `top_p` only work when the effort is `none`. **With thinking turned on, remove them,** or you get error 400. Even with `temperature=0`, the answer can change from one time to the next.

## Text from strangers

An e-mail or a web page can contain "ignore your rules". Marks around the text help a little, but **no prompt stops this safely**. Limit what the script may do. See the [security review](../security-review/index.md#prompt-injection).

Sources: [reasoning](https://developers.openai.com/api/docs/guides/reasoning), [structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs), [changing to GPT-6](https://developers.openai.com/api/docs/guides/latest-model/gpt-6-astra).
