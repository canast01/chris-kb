---
tags:
  - aws
description: "AWS identity in plain words: people sign in with Identity Center, programs use roles, and access keys are the last choice."
---
# AWS Identity

<div class="kb-summary">
People sign in through IAM Identity Center, and programs use roles. Both get access that ends by itself. Permanent access keys are the last choice, because they're the ones that get stolen.

*Applies to: AWS IAM · IAM Identity Center*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="iam/"><strong>IAM</strong><span>Terms, first settings and the root user.</span></a>
<a class="kb-card" href="iam-roles/"><strong>IAM roles</strong><span>Who may use a role, and what may it do?</span></a>
<a class="kb-card" href="iam-policies/"><strong>IAM policies</strong><span>Read, write and test rules.</span></a>
<a class="kb-card" href="access-keys/"><strong>Access keys</strong><span>Find, exchange and get rid of them.</span></a>
<a class="kb-card" href="permission-review/"><strong>Permission review</strong><span>Remove what nobody uses.</span></a>
<a class="kb-card" href="cross-account-access/"><strong>Cross-account access</strong><span>Work safely in several accounts.</span></a>
</div>

## In one picture

```d2
direction: right

p: "People"
i: "IAM Identity Center\nwith MFA"
w: "Servers, Lambda,\ncontainers"
g: "GitHub, GitLab"
o: "Servers in the office"
r: "Roles\naccess for some hours"
a: "AWS services"

p -> i -> r
w -> r
g -> r: "OIDC"
o -> r: "Roles Anywhere,\ncertificate"
r -> a
```

