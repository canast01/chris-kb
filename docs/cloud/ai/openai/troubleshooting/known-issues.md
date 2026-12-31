---
tags:
  - cloud
  - ai
  - openai
description: "OpenAI API error codes: what 400, 401, 403, 404, 429, 500 and 503 mean, and whether it helps to try again."
---
# OpenAI API Error Codes

<div class="kb-summary">
What each error means, and whether trying again helps.

*Applies to: OpenAI API, checked on 2026-12-31*
</div>

!!! danger "gpt-4o and gpt-4.1 stop on 14 January 2027"
    `gpt-4o`, `gpt-4o-mini`, `gpt-4.1` and `gpt-4.1-mini` leave the OpenAI API on that day. Requests that name them will fail. OpenAI names **`gpt-6-luna`** as the replacement. [OpenAI's list](https://developers.openai.com/api/docs/deprecations). Azure has its own dates: version 2024-05-13 of `gpt-4o` ends on the same day, and the others in April 2027. [Microsoft's list](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
e: "Error 429"
q: "What does\nerror.code say?" {shape: diamond}
s: "Too fast"
m: "Money or limit"
w: "Wait, as Retry-After says"
o: "Ask who pays.\nWaiting doesn't help"
e -> q
q -> s -> w
q -> m -> o
```

## Before you begin

- Read `error.code` and `error.message`, and not only the HTTP number
- Look at [status.openai.com](https://status.openai.com/)

## Error codes

| HTTP | Meaning | Do this | Again? |
|---|---|---|---|
| 400 | Something in the request is wrong | Read the message. After a change of model, check `temperature` and `top_p` | No |
| 401 | Key is wrong, or your address isn't allowed | Check the key, the organisation and the IP list | No |
| 403 | Country isn't supported | See OpenAI's list of countries | No |
| 404 `model_not_found` | Model is gone, misspelled, or not allowed for you | Look at the [end dates](https://developers.openai.com/api/docs/deprecations) | No |
| 429 rate limit, `slow_down` | Too many requests | Wait as long as `Retry-After` says | **Yes** |
| 429 `credit_balance_exhausted` | No credit left | Ask who pays | No |
| 429 `project_spend_limit_exceeded` | Your project's hard limit | Check why, before you raise it | No |
| 429 `organization_spend_limit_exceeded` | The hard limit of your organisation | Ask its owner | No |
| 429 `organization_usage_limit_exceeded` | The limit that OpenAI gave you | Ask for a higher one | No |
| 500 | Error at OpenAI | Wait a little | **Yes** |
| 503 `server_is_overloaded` | The model is too busy | Wait longer each time, and stop after some tries | **Yes** |

## Models that end soon

| Model | Ends | OpenAI's replacement |
|---|---|---|
| `gpt-5`, `o3` | Ended on 2026-12-11 | See the list |
| `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, `gpt-4.1-mini` | **2027-01-14** | `gpt-6-luna` |
| `gpt-5.1` | 2027-04-01 | `gpt-6.2-sol` |

Put a reminder in your calendar to read [this list](https://developers.openai.com/api/docs/deprecations) every month.

Sources: [error codes](https://developers.openai.com/api/docs/guides/error-codes), [end dates](https://developers.openai.com/api/docs/deprecations).

## See also

- [Troubleshooting](index.md)
- [API Notes](../api-notes/index.md)
- [Security Review](../security-review/index.md)
