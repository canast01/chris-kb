---
tags:
  - operations
  - security
description: "Security operations: runbooks for certificates and passwords, how long to keep logs, and how to connect events into one story."
---
# Security — Operations

<div class="kb-summary">
Daily security work.

*Applies to: Windows, Linux and SIEM systems*
</div>

<div class="kb-grid kb-grid-2">

<a class="kb-card" href="runbooks/">
  <strong>Runbooks</strong>
  <span>Certificates, admin passwords, firewall rules, rights.</span>
</a>

<a class="kb-card" href="log-retention/">
  <strong>Log Retention</strong>
  <span>How long to keep logs, and where.</span>
</a>

<a class="kb-card" href="event-correlation/">
  <strong>Event Correlation</strong>
  <span>Connect events from many systems.</span>
</a>

<a class="kb-card" href="faq/">
  <strong>FAQ</strong>
  <span>Short answers.</span>
</a>

</div>

## A simple rhythm

| How often | What |
|---|---|
| Every day | Look at alerts and failed logins |
| Every week | Certificates that end in the next 30 days, new holes in your systems |
| Every month | Install updates, check that logs still arrive |
| Every three months | Review admin rights and firewall rules |

This is a suggestion. Your own rules or a standard such as PCI DSS can ask for more.
