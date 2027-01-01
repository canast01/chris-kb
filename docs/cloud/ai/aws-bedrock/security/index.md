---
tags:
  - ai
  - aws
  - security
description: "Secure Amazon Bedrock: allow only chosen models, private network access, guardrails with their limits, encryption and the audit trail."
---
# Bedrock Security

<div class="kb-summary">
Who may use which model, with which data?

*Applies to: Amazon Bedrock*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Person or application"
b: "IAM: may use\nthis model?"
c: "Private endpoint"
d: "Guardrail checks\nthe question"
e: "Model"
f: "Guardrail checks\nthe answer"
a -> b -> c -> d -> e -> f
```

## Before you begin

- Rights to change IAM, network and Bedrock
- A list: which application needs which model, and which data goes in
- Test each change outside production first

## 1. Allow only chosen models

Models switch themselves on with the first call. Without a limit, everybody with Bedrock rights can use **all**, also the expensive ones. The policy is on [Model access](../model-access/index.md#allow-only-some-models).

- Applications: **IAM roles**. No keys in code.
- Long API keys: only for trying out. Forbid them in production with a service control policy.

## 2. Private network

```bash
aws ec2 create-vpc-endpoint --vpc-endpoint-type Interface \
  --vpc-id <vpc-id> --subnet-ids <subnet-1> <subnet-2> \
  --security-group-ids <sg-id> --private-dns-enabled \
  --service-name com.amazonaws.<region>.bedrock-runtime
```

| Ending of the name | For |
|---|---|
| `bedrock-runtime` | Calls to models |
| `bedrock` | Settings |
| `bedrock-agent-runtime` | Questions to knowledge bases and agents |
| `bedrock-agent` | Settings of knowledge bases and agents |

The security group must allow port 443 from your application. Each endpoint costs money each hour.

## 3. Guardrails

| Part | Stops |
|---|---|
| Content filters | Hate, violence, sexual content, attacks on the prompt |
| Denied topics | Themes you name |
| Sensitive information | Blocks or hides names, card numbers and more |
| Grounding check | Answers that aren't in your documents |

- A guardrail works **only if the call names it**. With the IAM condition `bedrock:GuardrailIdentifier` you can force it.
- Use a fixed version, not `DRAFT`.
- It isn't perfect. Don't give a model data that this user may not see.

## 4. Keys and logs

- Data is encrypted. With your **own KMS key** you control who can read guardrails, knowledge bases and logs.
- **CloudTrail** shows who called which model. Calls to agents and knowledge bases are *data events*: you must switch them on.
- What people typed is only in the [invocation log](../monitoring/index.md).

## Check

- [ ] A role without rights gets `AccessDeniedException`
- [ ] A model that isn't allowed can't be called
- [ ] From the private network, the name of the service gives a **private** address
- [ ] A test question with a card number is blocked or hidden

Sources: [private endpoints](https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html), [guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html), [CloudTrail](https://docs.aws.amazon.com/bedrock/latest/userguide/logging-using-cloudtrail.html), [data protection](https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html)

## See also

- [Monitoring](../monitoring/index.md)
- [Model access](../model-access/index.md)
