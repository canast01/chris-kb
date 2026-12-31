---
tags:
  - security
description: "Security pages: what to do in an incident, certificates, sign-in and MFA, patches, audits, data protection, CyberArk and Venafi."
---
# Security

<div class="kb-summary">
What to do in an incident, and how to keep systems, logins and data safe.

*Applies to: Windows, Linux, Microsoft Entra ID, CyberArk and Venafi*
</div>

## Something is wrong

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="incident-handling/">
  <strong>Security Incident</strong>
  <span>What to do first, and who to tell.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>Login and certificate problems.</span>
</a>

<a class="kb-card" href="certificates/">
  <strong>Certificates</strong>
  <span>Renew, check and repair.</span>
</a>

</div>

## Logins

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="mfa/">
  <strong>MFA</strong>
  <span>Which methods stop phishing.</span>
</a>

<a class="kb-card" href="saml-configuration/">
  <strong>SAML</strong>
  <span>Single sign-on for apps.</span>
</a>

<a class="kb-card" href="ldap-integration/">
  <strong>LDAP</strong>
  <span>Connect an app to Active Directory.</span>
</a>

<a class="kb-card" href="access-review/">
  <strong>Access Review</strong>
  <span>Who still needs which rights?</span>
</a>

<a class="kb-card" href="products/cyberark/">
  <strong>CyberArk</strong>
  <span>Admin passwords and recorded sessions.</span>
</a>

</div>

## Find and close holes

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="vulnerability-management/">
  <strong>Vulnerabilities</strong>
  <span>Which holes to close first.</span>
</a>

<a class="kb-card" href="patch-compliance/">
  <strong>Patches</strong>
  <span>Which servers miss updates.</span>
</a>

<a class="kb-card" href="security-monitoring/">
  <strong>Monitoring</strong>
  <span>Which logs and events matter.</span>
</a>

<a class="kb-card" href="security-audit/">
  <strong>Security Audit</strong>
  <span>What to check, and what counts as proof.</span>
</a>

<a class="kb-card" href="compliance-standards/">
  <strong>Standards</strong>
  <span>ISO 27001, PCI DSS, NIST, CIS, SOC 2.</span>
</a>

</div>

## Data and daily work

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="data-protection/">
  <strong>Data Protection</strong>
  <span>Classify, encrypt, keep and delete data.</span>
</a>

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>Runbooks, logs and connecting events.</span>
</a>

<a class="kb-card" href="products/venafi/">
  <strong>Venafi</strong>
  <span>Manage many certificates.</span>
</a>

</div>

## If you suspect an attack

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Don't switch it off"
b: "Cut it from\nthe network"
c: "Tell the\nsecurity team"
d: "Write down time\nand what you saw"
e: "Follow the\nincident page"
a -> b -> c -> d -> e
```

Switching off deletes traces in memory. See [Security Incident](incident-handling/index.md).
