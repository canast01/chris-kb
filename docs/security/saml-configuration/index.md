---
tags:
  - security
  - saml-configuration
search:
  boost: 1.5
description: "How SAML single sign-on works, the values each side needs, group limits in Microsoft Entra ID, security settings, and common errors."
---
# SAML Configuration

<div class="kb-summary">
How SAML single sign-on works, and the values both sides need. The steps are in Procedures.

*Applies to: SAML 2.0 with Microsoft Entra ID (formerly Azure AD) or Okta*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="operations/"><strong>Procedures</strong><span>Set up Entra ID or Okta, change claims, replace the signing certificate, fix failed sign-ins.</span></a>
<a class="kb-card" href="operations/faq/"><strong>FAQ</strong><span>Token lifetime, missing groups, InResponseTo errors, people who leave.</span></a>
<a class="kb-card" href="release-notes/"><strong>Changes to Know About</strong><span>Serious SAML security problems and the versions that fix them.</span></a>
</div>

## Check Your Application First

- **Check that the application supports SAML.** Some use OpenID Connect instead. **vCenter's own identity provider setting is one of them.** See [MFA for vCenter](../mfa/operations/index.md#mfa-for-vcenter). VMware Cloud Foundation 9.0 single sign-on accepts both
- **Keep a local administrator account** in the application, in case single sign-on breaks

## How a Sign-in Works

Two names appear everywhere. The **service provider (SP)** is the application. The **identity provider (IdP)** is Entra ID or Okta.

```d2
shape: sequence_diagram
b: Browser
sp: "Application (SP)"
idp: "Entra ID or Okta (IdP)"
b -> sp: "1. Open the application"
sp -> b: "2. Go to the IdP with this request"
b -> idp: "3. Sign in, with MFA"
idp -> b: "4. Signed answer: who you are, your groups"
b -> sp: "5. Send the answer to the ACS URL"
sp -> sp: "6. Check signature, audience and time"
sp -> b: "7. Signed in"
```

The application and the IdP never talk to each other directly here. Everything goes through the browser.

## Values Both Sides Need

| Value | Comes from | Notes |
|---|---|---|
| Entity ID of the application | Application | Called **Identifier** in Entra ID, **Audience URI** in Okta |
| ACS URL | Application | Where the answer is sent. Called **Reply URL** in Entra ID, **Single sign-on URL** in Okta. Must match exactly |
| Entity ID of the IdP | IdP | In Entra ID: `https://sts.windows.net/<tenant-id>/` |
| Sign-in URL of the IdP | IdP | In Entra ID: `https://login.microsoftonline.com/<tenant-id>/saml2` |
| Signing certificate | IdP | The application uses it to check the signature |
| NameID | Agree on both sides | Identifies the user. See below |

If both products can import **metadata**, a file with these values, use that. It avoids typing mistakes.

### Choose the NameID Carefully

An email address is easy to read, but it can change, and it can later be given to another person. That person would then get the old user's account. If the application allows it, use a value that never changes, such as the employee number or the Entra object ID. Don't change it later without a plan, because users can lose their existing accounts.

## Groups

| Topic | Entra ID |
|---|---|
| What is sent | Object IDs by default, not names. Map those in the application, or choose names for groups that are synced from Active Directory |
| Limit | **150 groups.** A user in more than 150 gets no group list at all, and so has no role |
| Best way around it | Choose **Groups assigned to the application** |
| Nested groups | Not included with that choice. The user must be a direct member of the assigned group |

## Security Settings

| Setting | Advice |
|---|---|
| Signed answer | Always. The application must refuse unsigned ones. If both sides support it, sign the response **and** the assertion |
| Signing method | SHA-256. SHA-1 is only for old applications |
| Signed requests | Optional. It proves that the request came from your application. It does **not** protect the answer. In Entra ID it also stops sign-ins that start from My Apps, and the **Test** button |
| Encrypted assertion | Optional. The connection is already encrypted. Useful if the answer holds personal data |
| Local sign-in | Turn it off for normal users. Keep one emergency account, with its password in the vault and an alert when it's used |
| Updates | Keep the application's SAML code up to date. See [Changes to Know About](release-notes.md) |

## Signing Certificate

An Entra ID signing certificate lasts three years by default. Entra ID sends an email 60, 30 and 7 days before the end, but only to the addresses on its list. Add a shared mailbox there. Follow [Replace the Signing Certificate](operations/index.md#replace-the-signing-certificate).

## Common Problems

| What you see | Likely cause |
|---|---|
| Invalid signature | The IdP has a new certificate and the application still has the old one |
| `AADSTS50011` | The ACS URL isn't in the Reply URL list |
| `AADSTS50105` | The user isn't assigned to the application |
| `AADSTS700016` | The Entity ID doesn't match, or it's the wrong tenant |
| Wrong audience | The application's Entity ID is different on the two sides |
| User not found | The NameID isn't what the application expects |
| No role after sign-in | No groups were sent. See [Groups](#groups) |
| "Not yet valid" or "expired" | The clock on the application server is wrong |
| Sign-in goes round in a loop | The application doesn't keep its session. Check its cookies, public URL and load balancer |

The steps are in [Fix a Failed Sign-in](operations/index.md#fix-a-failed-sign-in).

## Set Up Your Product

- [Jira](../../itsm/jira/security/authentication/index.md)
- [Confluence](../../itsm/confluence/security/authentication/index.md)
- [ServiceNow](../../itsm/servicenow/security/authentication/index.md)
- [ONTAP System Manager](../../storage/products/netapp/ontap/security/authentication.md)
- [CyberArk](../products/cyberark/security/authentication/index.md)
- [VMware Cloud Foundation](../../virtualization/vmware/products/vmware-cloud-foundation/security/authentication.md)

## See also

- [SAML Configuration Procedures](operations/index.md)
- [Multi-Factor Authentication](../mfa/index.md)
- [LDAP Integration](../ldap-integration/index.md)
- [Microsoft: group claims](https://learn.microsoft.com/entra/identity/hybrid/connect/how-to-connect-fed-group-claims)
