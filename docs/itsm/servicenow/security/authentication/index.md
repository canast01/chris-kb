---
tags:
  - servicenow
  - security
description: "ServiceNow authentication: SSO, MFA rules since Yokohama, emergency accounts, OAuth client credentials for integrations, and restrictions for basic authentication."
---
# ServiceNow Authentication

<div class="kb-summary">
People sign in with single sign-on and MFA. Programs use OAuth with their own account. Passwords in ServiceNow itself are only for emergencies.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

u: "Person"
i: "Identity provider\nwith MFA"
s: "ServiceNow"
p: "Program"
t: "Token,\nshort-lived"

u -> s: "opens"
s -> i: "please check"
i -> s: "signed answer"
p -> t: "client ID and secret"
t -> s: "each request"
```

## Before you begin

- Role `admin`, for OAuth `oauth_admin` or `mi_admin`.
- **Keep a second browser signed in as administrator** while you change the sign-in. An error can lock everybody out.
- Try it on a test instance first.

## Single sign-on

1. Activate the plugin for *Multiple Provider Single Sign-On* and go to **Multi-Provider SSO** → **Identity Providers**.
2. Create one with the metadata address of your provider (Entra ID, Okta and others).
3. In the provider: create the application, assign **groups**.
4. Which field connects the two accounts? Best is one that never changes. Email addresses change after a marriage.
5. **Test Connection**. Only after a success, activate it.
6. Test with a normal user, then switch it on for all.

Watch the end date of the provider's signing certificate. If it expires, nobody gets in. Set a reminder for 60 days before.

## MFA

- With SSO: turn it on **at the identity provider**. Then it's valid for all applications.
- Without SSO: since the **Yokohama** release, ServiceNow requires MFA by default for sign-ins with a password or LDAP. After an upgrade, users have a transition time to set it up, 30 days by default.
- External users (`snc_external`) aren't included in the default rule.
- Property: `glide.authenticate.multifactor` = `true`.

## Local accounts

- For users with SSO, **prevent the local sign-in**. Otherwise an old password is still a way in, past your MFA.
- Keep **two emergency accounts** with long passwords and MFA in the vault, for the case that SSO fails. Test them every three months, and send an alert for each use.

## Programs

Use the OAuth grant type *client credentials*: the program gets a token for a short time, no password of a person is involved.

1. Create a user `svc_…`: *Web service access only*, only the necessary roles.
2. The property `glide.oauth.inbound.client.credential.grant_type.enabled` must be `true`. Without it, this type is off.
3. **Machine Identity Console** → **Inbound integrations** → **New integration** → **OAuth - Client credential grant**. Enter the user as *OAuth application user*.
4. Limit it to the APIs that it needs (*auth scope*).
5. Put the client secret in your vault.

```bash
# Values come from the vault, not from the command history
read -r  -p 'Client ID: ' CID
read -rs -p 'Client secret: ' CSECRET; echo
TOKEN=$(printf 'grant_type=client_credentials&client_id=%s&client_secret=%s' "$CID" "$(printf %s "$CSECRET" | jq -sRr @uri)" |
  curl -fsS --data @- "https://<instance>.service-now.com/oauth_token.do" | jq -r .access_token)
printf 'header = "Authorization: Bearer %s"\n' "$TOKEN" |
  curl -fsS -K - "https://<instance>.service-now.com/api/now/table/incident?sysparm_limit=1&sysparm_fields=number"
unset CSECRET TOKEN
```

The secret goes through standard input, so it isn't visible in the process list.

**Don't use the type *password* (ROPC).** ServiceNow recommends turning it off: `glide.oauth.inbound.ropc.grant_type.disabled` = `true`.

## Basic authentication

User name and password with each request: still possible, but no MFA. Newer releases have a restriction for it that ServiceNow recommends:

| Property | Recommended |
|---|---|
| `glide.authenticate.basic_auth.restriction.active` | `true` |
| `glide.authenticate.basic_auth.allow_snc_external` | `false` |
| `glide.authenticate.basic_auth.allowed_users` | Empty, or a few checked service accounts |

First find out who still uses it: *Security Center* shows integration accounts that aren't marked as *Web service access only*. Then change them one by one. Switching it on without looking stops integrations.

With **REST API access policies**, you can also limit accounts to certain IP addresses and types of sign-in.

## Verify

- [ ] New private browser window: goes to the identity provider and asks for MFA
- [ ] A user with SSO **can't** get in at `/login.do` with a password
- [ ] A blocked user can't get in, and is also inactive in ServiceNow
- [ ] Emergency account works
- [ ] Integration runs with OAuth

## Sources

- [MFA enforcement](https://www.servicenow.com/docs/r/platform-security/authentication/mfa-enforcement.html)
- [Client credentials](https://www.servicenow.com/docs/r/platform-security/authentication/configure-an-oauth-client-credential-grant.html)
- [Restrict basic authentication](https://www.servicenow.com/docs/r/platform-security/instance-security-hardening-settings/sc-enable-basic-auth-restriction.html)
- [Disable local login for SSO users](https://www.servicenow.com/docs/r/platform-security/instance-security-hardening-settings/sc-disable-local-login-for-users-with-single-sign-on-sso-enabled.html)

## See also

- [ServiceNow Access Control](../access-control/index.md)
- [ServiceNow Hardening](../hardening/index.md)
