---
tags:
  - cloud
  - ai
  - openai
description: "OpenAI API notes: keys, usage tiers, rate limit headers, counting tokens, retries and prices, with tested parameters."
---
# OpenAI API Notes

<div class="kb-summary">
Keys, limits, tokens and retries, in short.

*Applies to: OpenAI API, checked on 2026-12-31*
</div>

!!! danger "gpt-4o and gpt-4.1 stop on 14 January 2027"
    `gpt-4o`, `gpt-4o-mini`, `gpt-4.1` and `gpt-4.1-mini` leave the OpenAI API on that day. Requests that name them will fail. OpenAI names **`gpt-6-luna`** as the replacement. [OpenAI's list](https://developers.openai.com/api/docs/deprecations). Azure has its own dates: version 2024-05-13 of `gpt-4o` ends on the same day, and the others in April 2027. [Microsoft's list](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
r: "Send a request"
q: "Error?" {shape: diamond}
t: "429 for speed,\n500 or 503"
w: "Wait, then again"
s: "400, 401, 404, or\n429 for money"
f: "Stop, and fix it"
d: "Done"
r -> q
q -> d: "no"
q -> t
q -> s
t -> w -> r
s -> f
```

## Key

```bash
read -rs OPENAI_API_KEY && export OPENAI_API_KEY   # typed, not saved in the history
curl -s https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY" | jq -r '.data[].id' | sort
```

This also shows which models your key can use. Make **one project for each application**, with its own key.

## Limits

Limits count requests (RPM) and tokens (TPM) for each minute. They depend on the model and on your tier.

| Tier | Total credit bought | OpenAI's limit for each month |
|---|---|---|
| Build | $5 | $500 |
| Launch | $100 | $5,000 |
| Grow | $500 | $200,000 |

Your real limits are in the dashboard under *Limits*, and in the headers of each answer:

| Header | Meaning |
|---|---|
| `Retry-After` | How long to wait |
| `x-ratelimit-remaining-requests` | Requests that you have left |
| `x-ratelimit-remaining-tokens` | Tokens that you have left |

## Count tokens first

```python
count = client.responses.input_tokens.count(
    model="gpt-6-luna",
    input=text,
)
print(count.input_tokens)
```

This asks OpenAI, so it fits the model that you use. The text goes to OpenAI too.

## Retries

The Python package already tries again by itself after a connection error, 429 and 500 or higher. You only set how often:

```python
from openai import OpenAI

client = OpenAI(max_retries=5, timeout=60.0)  # seconds
```

**Don't build a second loop around it.** The retries would multiply. And don't repeat a 429 that's about money or a spending limit, because waiting doesn't help.

## Prices

For one million tokens, on 2026-12-31:

| `gpt-6-luna` | Price |
|---|---|
| Input | $0.10 |
| Input from the cache | $0.01 |
| Output | $0.50 |

It takes up to 922,000 input tokens. Above 272,000, the whole request costs more. Batches cost half. [All prices](https://developers.openai.com/api/docs/pricing).

Sources: [rate limits](https://developers.openai.com/api/docs/guides/rate-limits), [token counting](https://developers.openai.com/api/docs/guides/token-counting), [gpt-6-luna](https://developers.openai.com/api/docs/models/gpt-6-luna).
