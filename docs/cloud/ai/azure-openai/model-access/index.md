---
tags:
  - cloud
  - ai
  - azure
description: "Azure OpenAI model access: which models your region has, how quota works, how to ask for more, and when you need a form."
---
# Azure OpenAI Model Access

<div class="kb-summary">
Which models you can use, how much, and until when.

*Applies to: Azure OpenAI (Microsoft Foundry), checked on 2026-12-31*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
r: "Is the model in\nyour region?"
q: "Enough quota?"
e: "How long does\nit still live?"
d: "Create the deployment"
r -> q -> e -> d
```

## Which models are there?

```bash
az cognitiveservices model list --location swedencentral \
  --query "[?kind=='OpenAI'].{model:model.name, version:model.version, types:join(', ', model.skus[].name)}" \
  --output table
```

This is better than any list on a web page, because it changes often.

## Do you need permission?

Normally not. You need a form from Microsoft only for:

- models that Microsoft calls *Limited Access*
- turning content filters partly or fully **off**
- changing the abuse monitoring

You can make the filters stricter or a bit less strict without a form.

!!! note "Changes on 15 January 2027"
    For models that come out on or after this day, Microsoft no longer offers modified abuse monitoring. It stays for older models, if you already have the approval.

## Quota

Quota is the number of tokens a minute (TPM) that your **subscription** may use, for each region, model and type. All deployments share it.

```bash
az cognitiveservices usage list --location swedencentral --output table
```

**Ask for more:** Foundry portal → *Manage* → *Quota* → *Request quota*. Microsoft can say no, above all when you don't use what you have.

A second resource in the same region **doesn't** give you more. It shares the same quota.

## See what's left

```python
raw = client.responses.with_raw_response.create(
    model="<deployment>", input="Hi", store=False)
for name in ("x-ratelimit-remaining-requests", "x-ratelimit-remaining-tokens"):
    print(name, raw.headers.get(name))
print(raw.parse().output_text)
```

## If one region fails

- *Global* and *Data Zone* types already spread the work. But **your resource is still in one region**
- For more safety, have a second resource in another region, with the same deployment names
- Use a gateway, such as Azure API Management, that changes over when one fails. Choosing one at random isn't enough
- Test it twice a year

## End dates

Microsoft tells you at least **60 days** before a normal model ends, and 15 days for a preview. The e-mail goes to the owners of the subscription. **Check that somebody reads it.** [All dates](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule).

Sources: [quota](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/quota), [limited access](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/openai/limited-access), [how models end](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirements), [second region](https://learn.microsoft.com/en-us/azure/foundry-classic/openai/how-to/business-continuity-disaster-recovery).
