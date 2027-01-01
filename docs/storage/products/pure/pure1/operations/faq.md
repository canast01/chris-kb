---
description: "Pure1 FAQ from Everpure's public documentation."
tags:
  - pure1
  - faq
  - operations

---
# Pure1 — FAQ

<div class="kb-summary">
Answers to common Pure1 questions: what it is, whether anything is installed, how the API authenticates, which API version is current, and which exam covers it.

*Applies to: Everpure (formerly Pure Storage) Pure1 Manage, SaaS (public REST API 1.x, documented through 1.7)*
</div>

## Answers

<!-- b1-p1 -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com), the Everpure Certified Pure1 Professional exam objectives, the official Pure1 REST API 1.7 specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)) and Everpure's Python client ([py-pure-client](https://github.com/PureStorage-OpenConnect/py-pure-client)). Pure1 Manage screens change often; check the in-product help for your view. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_q: "Question"
n_f: "This FAQ"
n_q -> n_f
```

## Answers

### Is anything installed for Pure1?

No. Pure1 is a cloud service; arrays send telemetry with phone home. VM Analytics uses a collector
on the Everpure VMware appliance.

### How does the API authenticate?

OAuth 2.0 token exchange: a JWT signed with your private key, sent to `/oauth2/1.0/token`.

### Which API version is current?

1.7 in the public specification; `1.latest` points to the newest.

### Is there a Pure1 CLI?

No. Use the REST API or `py-pure-client`.

### Which certification covers Pure1?

Everpure Certified Pure1 Professional (P1P) ([Learning Path](../learning-path/index.md)).
