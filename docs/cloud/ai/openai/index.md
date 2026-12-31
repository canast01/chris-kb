---
tags:
  - cloud
  - ai
  - openai
description: "OpenAI API overview: which model to use, a first request with the Responses API, costs, and what happens to your data."
---
# OpenAI API

<div class="kb-summary">
Send text or images to a model, and get an answer back. Here is how to start, and what to watch.

*Applies to: OpenAI API, checked on 2026-12-31*
</div>

!!! danger "gpt-4o and gpt-4.1 stop on 14 January 2027"
    `gpt-4o`, `gpt-4o-mini`, `gpt-4.1` and `gpt-4.1-mini` leave the OpenAI API on that day. Requests that name them will fail. OpenAI names **`gpt-6-luna`** as the replacement. [OpenAI's list](https://developers.openai.com/api/docs/deprecations). Azure has its own dates: version 2024-05-13 of `gpt-4o` ends on the same day, and the others in April 2027. [Microsoft's list](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule).

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="api-notes/">
  <strong>API Notes</strong>
  <span>Keys, limits, tokens and retries.</span>
</a>

<a class="kb-card" href="automation-use-cases/">
  <strong>Automation Use Cases</strong>
  <span>Summaries, sorting tickets, search and batches.</span>
</a>

<a class="kb-card" href="prompt-patterns/">
  <strong>Prompt Patterns</strong>
  <span>Clear instructions, examples and fixed output.</span>
</a>

<a class="kb-card" href="security-review/">
  <strong>Security Review</strong>
  <span>Your data, keys and prompt injection.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>Find the reason for an error.</span>
</a>

<a class="kb-card" href="troubleshooting/known-issues/">
  <strong>Error Codes</strong>
  <span>What each error means.</span>
</a>

</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Your script"
k: "Key from a\nsecret store"
o: "OpenAI API"
c: "Check the answer"
u: "Use it"
k -> a
a -> o: "instructions\nand input"
o -> c
c -> u
```

## Move away from gpt-4o

1. Find it: `grep -rnE 'gpt-4o|gpt-4\.1' .`
2. Change the model to `gpt-6-luna`, or to a bigger one from the table below.
3. Do you set `temperature` or `top_p`? Then also set the reasoning effort to `none`, or remove them. **Otherwise the request fails.**
4. Test with your own examples before 14 January. Answers will be different.

## Which model?

| Model | For |
|---|---|
| `gpt-6-luna` | Many simple requests at a low price |
| `gpt-6.2-sol` | Everyday work, with a balance of quality and price |
| `gpt-6.3-astra` | The hardest tasks |
| `text-embedding-3-small` | Search by meaning |

Models change often. Keep the name in **one** setting, and look at the [model list](https://developers.openai.com/api/docs/models) before you start something new.

## First request

```python
from openai import OpenAI

client = OpenAI()  # reads OPENAI_API_KEY

response = client.responses.create(
    model="gpt-6-luna",
    instructions="Answer in two short sentences.",
    input="What is a VLAN?",
    store=False,  # don't keep the response for later use
)
print(response.output_text)
```

OpenAI recommends the **Responses API** for new work. *Chat Completions* still works.

## Good to know

- **Your data:** OpenAI doesn't train its models with API data, unless you agree to it. Logs against abuse are normally kept for up to 30 days. See the [security review](security-review/index.md)
- **Cost:** you pay for input and output, and output costs more. Thinking (*reasoning*) counts as output
- **Spending:** an *alert* stops nothing. Only *Enforce a hard limit* blocks requests, and even that can be a little late
- **Answers can be wrong.** Check them before a script acts on them

Sources: [models](https://developers.openai.com/api/docs/models), [gpt-6-luna](https://developers.openai.com/api/docs/models/gpt-6-luna), [your data](https://developers.openai.com/api/docs/guides/your-data), [spend limits](https://developers.openai.com/api/docs/guides/spend-limits), [change to Responses](https://developers.openai.com/api/docs/guides/migrate-to-responses).
