---
tags:
  - security
description: "Sign in to Venafi: users from Active Directory, SAML or OIDC with MFA, certificates, API tokens with scopes, and the local master administrator."
---
# Venafi — Authentication

<div class="kb-summary">
How people and programs sign in to Venafi.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
u: "People"
s: "SAML or OIDC\nwith MFA"
p: "Programs"
t: "Token with\na small scope"
v: "Venafi"
u -> s -> v
p -> t -> v
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- **Access:** *Master Admin*
- **Changes:** a mistake can lock everyone out. Keep a second window open, where you're signed in as the **local** master administrator
- **Names:** replace anything in `<angle_brackets>` with your own value

## Ways to Sign In

| Way | Good for |
|---|---|
| SAML or OIDC, with your company sign-in | **People.** Your sign-in service asks for MFA |
| Windows sign-in | People in the domain |
| Client certificate | People with a smart card, and programs |
| User name and password from AD or LDAP | Only if nothing better works |
| Local user | Only the emergency account |
| Token | **Programs** |

For AD and LDAP, use an encrypted connection (LDAPS on port 636).

## The Local Master Administrator

You need this account for upgrades and for **every recovery**. If nobody knows the password, only the vendor can help.

- Keep a long password in a vault that works when Venafi and Active Directory are down
- Don't use it for daily work
- Set an alert for each sign-in

## Tokens

API keys are gone since version 21.3. Programs use tokens:

| | Default |
|---|---|
| Access token | Works for **90 days** |
| Refresh token | Gets a new access token. Works **once** |
| The whole grant | Ends after **1 year**. Then someone must sign in again |

- Send it as `Authorization: Bearer <token>`
- Note when each grant ends, and set a reminder. **An ended token is a common cause of failed renewals**
- Make the times shorter for programs that can refresh by themselves

## Allow a Program

1. Open **Platform > API > Integrations**, and create an integration, or import the vendor's file.
2. Give it the smallest scope that works:

    | Scope | Allows |
    |---|---|
    | `certificate` | Only reading |
    | `certificate:manage` | Requesting and renewing |
    | `certificate:manage,revoke` | Also revoking |

3. Allow only the user or group that needs it.
4. Give this user rights on **one** folder. The token never allows more than the user.

`vcert` uses the name `vcert-cli` and the scope `certificate:manage,revoke`, if you don't choose others.

## Turn Off a Token

If a token was seen by someone else, turn it off **at once**, and tell your security team:

```bash
vcert voidcred -u "$VCERT_URL"
```

This reads the token from `VCERT_TOKEN`. Then make a new one, and look in the log for what the old one did.

An administrator can also turn off the grant in the web page. Do this too when someone leaves.

!!! note "It can take some minutes"
    With the setting *Normal*, servers remember a sign-in for up to 5 minutes. *Strict* asks each time, but the vendor says that it's at least 40% slower.

## Error Codes

| Code | It means |
|---|---|
| 401 | The token has ended, was turned off, or is wrong |
| 403 | The scope is too small |
| 400 when you refresh | The grant has ended. Sign in again |

## Accounts for Services

The Windows services and the database use accounts too. Give the database account few rights. Use the **owner** only for upgrades.

Changing the database account to a *gMSA* gives an error in 26.2. See the [known issues](../../troubleshooting/known-issues.md#known-issues-in-262).

## Verify

- A normal user can sign in, and is asked for MFA
- A user who isn't in the right group **can't** sign in
- The emergency account works, and its use gives an alert

## See also

- [Access control](../access-control/index.md)
- [vcert commands](../../operations/cli-reference/index.md)
- [Vendor: ways to sign in](https://docs.venafi.com/Docs/current/TopNav/Content/identity-modern/c-alternate-authentication-options.php)
- [Vendor: set up tokens](https://docs.venafi.com/Docs/current/TopNav/Content/SDK/AuthSDK/t-SDKa-Setup-OAuth.php)
- [Vendor: scopes](https://docs.venafi.com/Docs/current/TopNav/Content/SDK/AuthSDK/r-SDKa-OAuthScopePrivilegeMapping.php)
