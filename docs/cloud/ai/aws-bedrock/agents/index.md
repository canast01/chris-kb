---
tags:
  - ai
  - aws
description: "Amazon Bedrock Agents Classic is closed to new customers since July 2026: what that means, what to use instead, and how to run existing agents."
---
# Bedrock Agents

<div class="kb-summary">
Closed to new customers. What to use now, and how to run old ones.

*Applies to: Amazon Bedrock Agents Classic*
</div>

!!! warning "Closed to new customers"
    Since **July 30, 2026** you can't sign up any more. AWS now calls it *Agents Classic*. If you already use it, it keeps working. AWS plans **no end date**, but also nothing new.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
u: "Question"
a: "Agent asks\nthe model"
q: "Needs data or\nan action?"
l: "Your function\n(Lambda)"
k: "Your documents"
r: "Answer"
u -> a -> q
q -> l: "action"
q -> k: "data"
q -> r: "no"
l -> a
k -> a
```

## What to use now

| You want | Use |
|---|---|
| A new agent with little code | **Bedrock AgentCore**, with its managed *harness* |
| Your own agent code | AgentCore with a framework, for example Strands Agents |
| Only answers from documents | A [knowledge base](../knowledge-bases/index.md). You need no agent |
| Move an old agent | The AgentCore command line can **import** it as a start |

Knowledge bases, guardrails and models aren't affected.

## Run an existing agent

| Word | Meaning |
|---|---|
| Draft | The version you work on |
| Version | A fixed copy: 1, 2, 3 … |
| **Alias** | A name that points to a version. Your application uses this name |

**After each change:** prepare, test, then publish.

```bash
aws bedrock-agent prepare-agent --agent-id <agent-id>

# test the draft in the console, then make version + alias in one step
aws bedrock-agent create-agent-alias --agent-id <agent-id> --agent-alias-name production

# later: move the alias to a new version. First note the old one, for the way back
aws bedrock-agent get-agent-alias --agent-id <agent-id> --agent-alias-id <alias-id>
aws bedrock-agent update-agent-alias --agent-id <agent-id> --agent-alias-id <alias-id> --agent-alias-name production
```

There is no command to create only a version. AWS makes one when you create or update an alias **without** naming a version.

**Go back:** update the alias with `--routing-configuration agentVersion=<old number>`.

## Safe actions

- An agent can call your functions **by itself**. Give each function only the rights it needs.
- Check all values in the function. They come from a model, and can be wrong.
- Let a person agree before something is deleted, paid or sent.

## Problems

| You see | Check |
|---|---|
| Change has no effect | Prepared? Does the alias point to the new version? |
| Function isn't called | Its description is unclear, or the function doesn't allow Bedrock to call it |
| `AccessDeniedException` | Rights of the agent role, [model access](../model-access/index.md) |
| Model is gone | Its end date has passed. Choose a new model, prepare, publish |

Sources: [AWS: maintenance mode](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-classic-maintenance-mode.html), [AWS: versions and aliases](https://docs.aws.amazon.com/bedrock/latest/userguide/deploy-agent.html)

## See also

- [Knowledge bases](../knowledge-bases/index.md)
- [Security](../security/index.md)
