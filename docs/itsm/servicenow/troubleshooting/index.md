---
tags:
  - servicenow
  - troubleshooting
search:
  boost: 1.5
description: "ServiceNow troubleshooting: where to start with sign-in problems, slow pages, MID Servers, email, imports and interfaces."
---
# ServiceNow — Troubleshooting

<div class="kb-summary">
First find out how many people are affected and since when. Then it's usually clear where to look.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="common-issues/"><strong>Common Issues</strong><span>Symptom, cause and solution.</span></a>
<a class="kb-card" href="diagnostics/"><strong>Diagnostics</strong><span>Find the cause: logs, slow queries, MID Server.</span></a>
<a class="kb-card" href="known-issues/"><strong>Known Issues</strong><span>Behavior that surprises people, from the documentation.</span></a>
<a class="kb-card" href="escalation/"><strong>Escalation</strong><span>Open a good case with Now Support.</span></a>
</div>

## Where do I start?

| Who or what is affected? | Look here first |
|---|---|
| Nobody can sign in | [Escalation](escalation/index.md), and at the same time your own network and single sign-on |
| One person | Their account, roles and browser: [Common Issues](common-issues/index.md) |
| One page, one list | [Diagnostics: slow](diagnostics/index.md#slow) |
| Discovery, imports, interfaces | [Diagnostics: MID Server](diagnostics/index.md#mid-server) |
| Since an upgrade or a clone | [Known Issues](known-issues.md) |

**What was changed last?** This question finds the cause more often than any log.
