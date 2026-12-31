---
tags:
  - cloud
  - ai
  - openai
description: "OpenAI API troubleshooting: test the key, read the error code, and fix empty, cut or slow answers step by step."
---
# OpenAI API Troubleshooting

<div class="kb-summary">
Find out why a request fails, or why the answer is empty, cut or slow.

*Applies to: OpenAI API, checked on 2026-12-31*
</div>

!!! danger "gpt-4o and gpt-4.1 stop on 14 January 2027"
    `gpt-4o`, `gpt-4o-mini`, `gpt-4.1` and `gpt-4.1-mini` leave the OpenAI API on that day. Requests that name them will fail. OpenAI names **`gpt-6-luna`** as the replacement. [OpenAI's list](https://developers.openai.com/api/docs/deprecations). Azure has its own dates: version 2024-05-13 of `gpt-4o` ends on the same day, and the others in April 2027. [Microsoft's list](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
s: "Request fails"
t: "Is OpenAI down?\nstatus.openai.com"
k: "Does the key work?"
c: "Read error.code"
f: "Fix it"
s -> t -> k -> c -> f
```

## Before you begin

- Write down the time, the model, the HTTP code, `error.code` and the header `x-request-id`
- **Never put the key into a ticket or a chat**

## 1. Is OpenAI down?

```bash
curl -s https://status.openai.com/api/v2/status.json | jq -r .status.description
```

## 2. Does the key work?

```bash
curl -s -o /dev/null -w '%{http_code}\n' https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

200 is good. 401 means that the key is wrong, deleted, or has a space at the end.

## 3. What does the error say?

```python
import openai

try:
    r = client.responses.create(model="gpt-6-luna", input="Hi")
except openai.APIStatusError as e:
    print(e.status_code, e.code, e.request_id)
    print(e.message)
except openai.APIConnectionError as e:
    print("No connection:", e.__cause__)
```

Then look at the [error codes](known-issues.md).

## No error, but a bad answer

| What you see | Common reason | Do this |
|---|---|---|
| Empty or cut answer | `max_output_tokens` is too small. Thinking counts too | Raise it, or lower the effort |
| Error 400 after a change of model | `temperature` or `top_p` together with thinking | Remove them |
| Fields are missing | JSON mode doesn't check fields | Use Structured Outputs |
| Refused | Safety rules | Look for `refusal` in the output. Don't just repeat it |
| Slow | Much thinking, or long output | Lower the effort, ask for less, or stream |
| Different answer each time | Normal | Test with many examples, not with one |

Was it cut? This shows the reason:

```python
print(r.status, r.incomplete_details)
```

## Show long answers at once

```python
stream = client.responses.create(model="gpt-6-luna", input=question, stream=True)
for event in stream:
    if event.type == "response.output_text.delta":
        print(event.delta, end="", flush=True)
```

## Verify

Send the same request three times. All three work, and the usage page shows them in the right project.

Sources: [error codes](https://developers.openai.com/api/docs/guides/error-codes), [streaming](https://developers.openai.com/api/docs/guides/streaming-responses), [reasoning](https://developers.openai.com/api/docs/guides/reasoning).

## See also

- [Error Codes](known-issues.md)
- [API Notes](../api-notes/index.md)
- [Security Review](../security-review/index.md)
