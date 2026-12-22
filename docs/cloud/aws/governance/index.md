---
tags:
  - aws
description: "AWS governance in plain words: separate accounts, limits for all of them, checks that run all the time, and tags that show the owner."
---
# AWS Governance

<div class="kb-summary">
Governance means that many teams can work freely, but nobody can do serious damage. Separate accounts, a few firm limits and automatic checks do most of the work.

*Applies to: AWS Organizations · AWS Config · AWS Control Tower*
</div>

```d2
direction: down

o: "Organization" {
  l: "Limits\nSCP, RCP"
  s: "Security OU"
  p: "Production OU"
  t: "Test OU"
}
c: "AWS Config\nand Security Hub"
r: "Findings go\nto the owner"

o -> c: "all accounts"
c -> r: "owner tag"
```

| Kind of control | Example | Tool |
|---|---|---|
| Prevent | Nobody can turn off the log | SCP, RCP, declarative policies |
| Discover | A bucket is public | AWS Config, Security Hub |
| Correct | Close the bucket by itself | Config with Systems Manager |

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="aws-organizations/"><strong>AWS Organizations</strong><span>Create, invite and close accounts.</span></a>
<a class="kb-card" href="account-structure/"><strong>Account structure</strong><span>Which accounts do we need?</span></a>
<a class="kb-card" href="service-control-policies/"><strong>Service control policies</strong><span>Limits that even administrators can't pass.</span></a>
<a class="kb-card" href="aws-config/"><strong>AWS Config</strong><span>What changed, and does it follow the rules?</span></a>
<a class="kb-card" href="tagging-standards/"><strong>Tagging standards</strong><span>Owner, costs, backup.</span></a>
<a class="kb-card" href="compliance-review/"><strong>Compliance review</strong><span>Evidence and exceptions.</span></a>
</div>
