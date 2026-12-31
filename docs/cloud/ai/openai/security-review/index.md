---
tags:
  - cloud
  - ai
  - openai
description: "OpenAI API security review: what is kept and for how long, prompt injection, personal data, keys, and a checklist before you go live."
---
# OpenAI Security Review

<div class="kb-summary">
What to check before a script sends company data to OpenAI.

*Applies to: OpenAI API, checked on 2026-12-31*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
d: "May this data\nleave the company?" {shape: diamond}
n: "Don't send it"
r: "Remove secrets\nand names"
a: "OpenAI API"
c: "Check the answer"
p: "A person approves\nrisky steps"
d -> n: "no"
d -> r: "yes"
r -> a -> c -> p
```

## What happens to your data?

| Question | Answer |
|---|---|
| Is it used for training? | **No,** unless your organisation agrees to it |
| How long are the logs against abuse kept? | Normally up to 30 days. They can hold your text |
| Are answers saved? | The Responses API saves them for at least 30 days, unless you set `store=False` |
| Files, and other saved objects | Many stay until you delete them |
| Can nothing be kept at all? | *Zero Data Retention* needs **approval from OpenAI**, and doesn't cover every function |

`store=False` doesn't turn off the logs against abuse.

## Prompt injection

Text from a ticket, a web page or a file can give the model orders. **No prompt stops this safely.** So limit the damage:

- [ ] The model has no right to delete, send or pay for something
- [ ] A person approves every step that changes something
- [ ] Tools get only the rights that they need, and only allowed values
- [ ] The script never runs text from the model as a command
- [ ] The model doesn't get secrets that the user may not see

## Personal data and secrets

- Send only what the task needs. Often the text without names is enough
- A search with patterns finds some e-mail addresses and card numbers, but **not names, and not everything else**. Don't rely on it alone
- Never send passwords, keys or full configuration files
- Ask your data protection officer first. You need a contract for personal data

## Keys

- Keep the key in a secret store, and not in code, a web page or an app
- One project and one key for each application, with only the rights that it needs
- Set a **hard** spending limit. A stolen key costs money quickly
- **Key lost?** Delete it in the dashboard at once, make a new one, and look at the usage

```bash
# AWS: read the key when the script starts
OPENAI_API_KEY=$(aws secretsmanager get-secret-value \
  --secret-id openai/api-key --query SecretString --output text)
export OPENAI_API_KEY
```

This needs a secret that holds only the key, as plain text.

## Certificates and laws

These change, so this page doesn't list them. Look at [OpenAI's Trust Portal](https://trust.openai.com/), and ask your compliance team. A certificate of OpenAI doesn't make **your** application compliant.

## Before you go live

- [ ] The owner of the data has agreed
- [ ] `store=False` is set, or there's a reason not to
- [ ] Your own logs don't hold secrets or personal data
- [ ] You tested it with bad and hostile input
- [ ] Someone gets a message when the costs jump
- [ ] It's clear what happens when OpenAI is down

Sources: [your data](https://developers.openai.com/api/docs/guides/your-data), [safety](https://developers.openai.com/api/docs/guides/safety-best-practices), [spend limits](https://developers.openai.com/api/docs/guides/spend-limits).
