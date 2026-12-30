---
tags:
  - saml-configuration
  - faq
  - operations
description: "Short answers about SAML token lifetime, missing groups, InResponseTo errors, slow sign-in, and what happens when someone leaves."
---
# SAML Configuration — FAQ

<div class="kb-summary">
Short answers to common questions about SAML single sign-on.

*Applies to: SAML 2.0 with Microsoft Entra ID (formerly Azure AD) or Okta*
</div>

## Where to Start

```d2
direction: down
a: "Where does it stop?" {shape: diamond}
b: "On the Microsoft or Okta page"
c: "On the application's page"
d: "Signed in, but no role"
e: "Read the sign-in log of the IdP"
f: "Read the application's log.\nCheck certificate, URLs and clock"
g: "Check the groups"
a -> b
a -> c
a -> d
b -> e
c -> f
d -> g
```

## Sessions

### How long is a SAML answer valid?

In Entra ID, one hour by default. That is how long the application may **accept** it, not how long the user stays signed in. The application sets its own session length.

So don't make it longer to give users a longer session. Change the session length in the application, or use **Sign-in frequency** in Conditional Access.

### Someone left the company. Is disabling the account enough?

Not always. They can't start a **new** sign-in, but an open session in the application can continue. SAML also doesn't delete the account in the application, and API tokens may still work. End the sessions and disable the account there too. If the application supports SCIM, it can do this automatically.

## Problems

### What does "InResponseTo" in an error mean?

The application got an answer to a question it doesn't remember asking. Common causes:

- The user saved the **IdP's** sign-in page as a bookmark, or used the Back button
- There are several application servers, and the answer reached a different one. Share the sessions between them, or keep each user on the same server
- The browser blocked the application's cookie

Don't turn the check off. It protects against stolen answers being used again.

### A user signs in but has no role. Why?

Probably no groups were sent. In Entra ID, that happens if the user is in more than 150 groups, or only in a nested group. See [Groups](../index.md#groups).

### Single sign-on is slow. Where do I look?

Use the browser's network view (F12) to see which step takes the time:

- **At the IdP:** often the MFA prompt
- **At the ACS URL:** the application. It may be looking up the user in LDAP or another service

## Changes

### How do I add another application?

Create a new one in the IdP for each application. Don't share one, because each needs its own Entity ID, groups and certificate dates. Follow [the setup steps](index.md#set-up-microsoft-entra-id).

### How do I replace the signing certificate without an outage?

Add the new certificate to the **application** first, then make it active in the IdP. See [Replace the Signing Certificate](index.md#replace-the-signing-certificate).

### What should I back up?

After each change, save the metadata of both sides, the list of claims and the assigned groups. Metadata has no private keys. If your application signs or decrypts, its private key belongs in the vault.

### Does fixing one application affect the others?

Normally not. In Entra ID, each application has its own signing certificate and settings. Before you change anything, check that you have the right application open. A **Conditional Access** change can affect all of them.

## See also

- [SAML Configuration](../index.md)
- [SAML Configuration Procedures](index.md)
- [Microsoft: token lifetimes](https://learn.microsoft.com/entra/identity-platform/configurable-token-lifetimes)
