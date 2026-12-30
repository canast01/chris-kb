---
tags:
  - operations
  - security
description: "Set up SAML single sign-on with Microsoft Entra ID or Okta, add claims, replace the signing certificate without an outage, and fix failed sign-ins."
---
# SAML Configuration — Procedures

<div class="kb-summary">
How to set up SAML single sign-on, replace the signing certificate without an outage, and fix failed sign-ins.

*Applies to: SAML 2.0 with Microsoft Entra ID (formerly Azure AD) or Okta*
</div>

## Before you begin

- **Role:** Cloud Application Administrator or Application Administrator in Entra ID, or an application administrator in Okta. Also an administrator in the application
- **Way back:** test the application's local administrator account now, and stay signed in with it in a second browser
- **Values:** the Entity ID and ACS URL from the application's own documentation
- **Not for vCenter:** vCenter's own identity provider setting uses OpenID Connect. See [MFA for vCenter](../../mfa/operations/index.md#mfa-for-vcenter)

## Set Up Microsoft Entra ID

1. In the Entra admin center, go to **Entra ID > Enterprise apps > New application**. Search the gallery first. If your product is there, its guide has the exact values.
2. If it isn't, choose **Create your own application**, then **Integrate any other application you don't find in the gallery (Non-gallery)**.
3. Open **Single sign-on** and choose **SAML**.
4. Edit **Basic SAML Configuration**:

| Field | Value |
|---|---|
| Identifier (Entity ID) | From the application, for example `https://app.corp.example.com/saml/metadata` |
| Reply URL (ACS URL) | From the application, for example `https://app.corp.example.com/saml/acs` |
| Sign on URL | The application's sign-in page |

5. Under **Attributes & Claims**, set the NameID and add the claims the application needs. For groups, choose **Groups assigned to the application**.
6. Under **SAML Certificates**, copy the **App Federation Metadata Url** or download the certificate. Add a shared mailbox to the notification addresses.
7. Enter the values in the application.
8. Under **Users and groups**, assign a small test group. Users must be **direct** members, because nested groups don't get access.
9. Check that **Properties > Assignment required?** is **Yes**. With **No**, everyone in the tenant can sign in.
10. Do the [sign-in test](#test-a-sign-in). Then assign the other groups.

## Set Up Okta

1. In the Okta Admin Console, go to **Applications > Applications > Create App Integration** and choose **SAML 2.0**.
2. Fill in:

| Field | Value |
|---|---|
| Single sign-on URL | The ACS URL |
| Audience URI (SP Entity ID) | The Entity ID of the application |
| Name ID format | What the application expects |
| Application username | The value that identifies the user |

3. Add the attribute statements, for example `email` with the value `user.email`.
4. If you need groups, add a **group attribute statement** with a filter that matches only this application's groups. Don't send all groups.
5. Finish. Take the metadata from the **Sign On** tab and enter it in the application.
6. On the **Assignments** tab, assign a small test group.
7. Do the [sign-in test](#test-a-sign-in).

## Add a Claim

1. Find the exact name the application expects. Capital letters count.
2. In Entra ID, open the application, then **Single sign-on > Attributes & Claims > Edit > Add new claim**. In Okta, edit the attribute statements in the SAML settings.
3. Enter the name and choose the source, for example `user.department`.
4. Sign in again and look for the claim in the answer. An open session keeps the old values.

For roles in Entra ID, create **app roles** and send `user.assignedroles`. That works better than groups if users are in many of them.

## Replace the Signing Certificate

Do it before the old one ends. The order depends on one question:

```d2
direction: down
n: "1. Create the new certificate in the IdP.\nLeave it inactive"
q: "Can the application trust\ntwo certificates at once?" {shape: diamond}
a: "2. Add the new one to the application.\nKeep the old one"
b: "3. Make the new one active in the IdP"
c: "2. Agree a short outage"
d: "3. Make the new one active, and change\nthe application straight after"
t: "4. Test a new sign-in"
r: "5. Remove the old certificate"
n -> q
q -> a: yes
a -> b
b -> t
q -> c: no
c -> d
d -> t
t -> r: it works
```

In Entra ID:

1. Open the application, then **Single sign-on**. Next to **SAML Certificates**, select **Edit**.
2. Choose **New Certificate**, set the end date and save. Its status is **Inactive**.
3. Download it from the **...** menu and add it to the application.
4. Choose **... > Make certificate active**.
5. Test with a new private browser window.

!!! danger "Has the old certificate already ended?"
    Then Entra ID starts to use a new certificate **as soon as you create it**, even while it's shown as inactive. Create it only when you are ready to change the application too.

**Does the sign-in fail?** Make the old certificate active again if it hasn't ended, and check which certificate the application has.

```bash
# End date and fingerprint of a downloaded certificate
openssl x509 -noout -enddate -fingerprint -sha256 -in idp-signing.cer
```

This needs the Base64 version. For the raw version, add `-inform der`.

## Test a Sign-in

1. Open a private browser window with the SAML-tracer extension allowed in it.
2. Go to the application's address and sign in as a **test user**, not as an administrator. In Entra ID, a Global Administrator can get in without being assigned.
3. In SAML-tracer, look at the answer sent to the ACS URL:

| Part | Should be |
|---|---|
| `Issuer` | The Entity ID of the IdP |
| `Audience` | The Entity ID of the application |
| `NameID` | The right user |
| `NotBefore`, `NotOnOrAfter` | Around the current time, in UTC |
| Attributes | All the claims and groups you need |

4. Check that the user has the right role, and no more than that.
5. Try a user who **isn't** assigned. That sign-in must fail.

!!! warning "Protect the trace"
    A SAML answer can let someone sign in as the user while it's still valid. It also holds personal data. Never put it in a ticket or on a website.

## Fix a Failed Sign-in

1. Where does it stop? If the error is on the Microsoft or Okta page, look in the IdP's sign-in log. If it's on the application's page, look in the application's log.
2. Is it one user or everyone? One user points to assignment, NameID or groups. Everyone points to a certificate, a URL or the clock.
3. Do the [sign-in test](#test-a-sign-in) and compare the values.
4. Fix the cause:

| Cause | Fix |
|---|---|
| Certificate | Compare the fingerprint in the application with the active one in the IdP |
| URL or Entity ID | Copy it again. `http` or `https`, capital letters and a `/` at the end all count |
| NameID | Send the value that the application has for this user |
| Clock | Linux: `chronyc tracking`. Windows: `w32tm /query /status` |
| Groups | Is the user in more than 150 groups, or only in a nested one? See [Groups](../index.md#groups) |

Never turn off the signature check to get people working again. Anyone could then sign in as anyone.

## Stop Using SAML for an Application

1. Sign in with the local administrator account.
2. Make sure users have another way to sign in, and tell them about it.
3. Turn off SAML in the application, and test.
4. In Entra ID, set **Properties > Enabled for users to sign-in?** to **No**. In Okta, deactivate the application.
5. Wait until you are sure. Then delete it in the IdP.

## Verify

- [ ] An assigned user can sign in and has the right role
- [ ] A user who isn't assigned can't sign in
- [ ] The local administrator account still works
- [ ] The certificate's end date is recorded, and the warning goes to a shared mailbox

## See also

- [SAML Configuration](../index.md)
- [SAML Configuration FAQ](faq.md)
- [Authentication Failures](../../troubleshooting/authentication-failures/index.md)
- [Microsoft: manage SAML certificates](https://learn.microsoft.com/entra/identity/enterprise-apps/tutorial-manage-certificates-for-federated-single-sign-on)
