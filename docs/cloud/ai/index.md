---
tags:
  - cloud
  - ai
description: "Cloud AI overview: choose between AWS Bedrock, Azure OpenAI and the OpenAI API, and what to check before you send company data."
---
# Cloud AI

<div class="kb-summary">
Use AI models through AWS, Azure or OpenAI.

*Applies to: AWS Bedrock, Azure OpenAI and the OpenAI API, checked on 2026-12-31*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="aws-bedrock/">
  <strong>AWS Bedrock</strong>
  <span>Models from several companies, inside AWS.</span>
</a>

<a class="kb-card" href="azure-openai/">
  <strong>Azure OpenAI</strong>
  <span>OpenAI models, inside Azure.</span>
</a>

<a class="kb-card" href="openai/">
  <strong>OpenAI API</strong>
  <span>OpenAI models, directly from OpenAI.</span>
</a>

<a class="kb-card" href="../../certifications/ai/">
  <strong>Certifications</strong>
  <span>Study notes about AI.</span>
</a>

</div>

## Which one?

| You want | Look at |
|---|---|
| Models from Anthropic, Meta, Amazon and others with AWS rights and bills | AWS Bedrock |
| OpenAI models with Entra ID, private endpoints and Azure bills | Azure OpenAI |
| The newest OpenAI models first, with little setup | OpenAI API |

## Before you send company data

1. **Ask who may allow it** in your company: security, data protection, and maybe the works council.
2. **Where is it processed?** Some types send text to other regions. [Azure types](azure-openai/deployments/index.md#which-type)
3. **How long is it kept,** and may people at the provider read it when something looks like abuse?
4. **Is it used for training?** Look in the contract, and not in a blog.
5. Leave out names, passwords and customer data if the task works without them.

**Models end.** Often after one to two years. Keep the name of the model in **one** setting, and look at the end dates every few months.
