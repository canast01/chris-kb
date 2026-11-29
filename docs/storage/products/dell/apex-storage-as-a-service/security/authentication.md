---
tags:
  - dell
  - security
description: "Sign-in basics for APEX storage: named accounts, MFA and safe handling of Dell AIOps API keys."
---
# APEX Storage as a Service — Authentication

<div class="kb-summary">
Sign-in basics for APEX storage: named accounts, MFA and safe handling of Dell AIOps API keys.

*Applies to: APEX Storage-as-a-Service*
</div>
![APEX Storage as a Service — Authentication](../../../../../assets/storage-dell-apex-storage-as-a-service-security-authenticati.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Agreement:** check your Dell agreement for who does each task, and for response times
- **Changes:** get approval before you change firewalls, hosts or storage

---

## People

- Use named accounts, and turn on multifactor authentication (MFA) wherever it's supported.
- The Dell portals and the arrays may use separate accounts. Check each product's guide
  before you set up single sign-on (SSO).
- Test SSO with a second account before you change the main sign-in method.
- Keep emergency access in a vault, limit who can use it, and review every use.

## Dell AIOps API keys

1. Create the key in Dell AIOps under **Admin / Integrations / API**.
2. Put the client ID and secret straight into a password vault.
3. Wait 5 to 10 minutes before you use the key.
4. Use a separate key for each tool, with only the access it needs.
5. When you replace a key, test the new one before you remove the old one. If a key may
   have leaked, revoke it straight away.

Tokens expire, but Dell's guide doesn't say when, so don't assume a set time. Keep
certificate checks on, because the token request contains the secret.

Source: [Dell AIOps: make your first calls](https://developer.dell.com/apis/807bd70d-d125-4ee6-9a41-4f61af66cffa/versions/1.1.0/docs/First-API-call.md)

---

## Related Reference

- [Standard LDAP Integration](../../../../../security/ldap-integration/index.md)
- [Standard SAML Configuration](../../../../../security/saml-configuration/index.md)

---

## See also

- [Apex Storage As A Service — Access Control](../access-control/)
- [Apex Storage As A Service — Hardening](../hardening/)
- [Apex Storage As A Service — Encryption](../encryption/)
