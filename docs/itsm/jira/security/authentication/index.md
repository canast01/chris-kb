---
tags:
  - jira
  - security
  - sso
  - tokens
search:
  boost: 1.5
description: "Set up sign-in for Jira: directories, SAML and OpenID Connect single sign-on, personal access tokens, API tokens and emergency access."
---
# Jira — Authentication

<div class="kb-summary">
How people and scripts sign in to Jira, and how to get back in if it fails.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
p: "Person"
j: "Jira"
i: "Sign-in service\nEntra ID, Okta"
s: "Script"
p -> j: "1"
j -> i: "2 who is this?"
i -> j: "3 signed answer"
s -> j: "token"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** system admin. For single sign-on, also an admin of your sign-in service
- **Changes:** a mistake can lock everyone out. **Prepare the [way back](#emergency-access) first**
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

## Which Way?

| Who | Data Center | Cloud |
|---|---|---|
| People | Single sign-on with a second factor | Single sign-on with Atlassian Guard |
| Scripts | Personal access token | API token with only the needed scopes, or OAuth 2.0 |
| Emergency | One local admin | One admin outside the sign-in service |

## Single Sign-On

Data Center supports SAML and OpenID Connect.

**Before:** HTTPS works, the base URL starts with `https://`, and all clocks are right. A clock that's some minutes wrong breaks the sign-in.

1. **System > Authentication methods > Add configuration**
2. Choose **SAML single sign-on** or **OpenID Connect single sign-on**
3. In the sign-in service, create an app for Jira. Copy these from Jira's page: *Assertion Consumer Service URL* and *Audience URL*
4. Copy back: issuer, address and certificate
5. **Username mapping:** the value must be **exactly the username in Jira**, not automatically the e-mail address
6. From 11.1, Jira signs its requests. Download its certificate there, and give it to the sign-in service
7. Save, but **keep the login form visible** for now
8. Test in a private window, with a normal person and an admin. Keep your own admin window open
9. Only then make single sign-on the default

!!! warning "The certificate has an end date"
    When it ends, nobody can sign in. Put the date in your calendar, and add the new certificate before.

Single sign-on doesn't always create accounts. Use the directory for that, or *Just-in-time provisioning*. Full guide: [Atlassian](https://confluence.atlassian.com/enterprise/saml-sso-for-atlassian-data-center-applications-857050705.html).

## Emergency Access

If the sign-in service is down, this address shows Jira's own login form:

```text
https://jira.example.com/login.jsp?auth_fallback
```

It works only if you turned it on **before**:

```bash
curl -sSf -u <admin> -X PATCH https://jira.example.com/rest/authconfig/1.0/sso \
  -H 'Content-Type: application/json' -d '{"enable-authentication-fallback": true}'
```

`curl` asks for the password. Never add `-k`: it turns off the certificate check, and someone could read the password.

- With this on, everyone with a **local password** can go around single sign-on and its second factor. Atlassian says to turn it off again after use
- **Decide:** leave it off and turn it on in the database during an emergency, or leave it on with one strong local account. [Both ways](https://support.atlassian.com/jira/kb/bypass-saml-authentication-for-jira-data-center/)

**No admin password at all?** Jira has a *recovery mode*. It needs access to the server and a restart. See [Atlassian's steps](https://support.atlassian.com/jira/kb/restore-passwords-to-recover-admin-user-rights-in-jira-server-and-data-center/). Remove the setting **and restart** afterwards, because it's an open door.

## Personal Access Tokens

For scripts in Data Center. A token has **all rights of its owner**, and works without the second factor.

**Create:** your picture > **Profile > Personal access tokens > Create token**. Set an end date. Jira shows the token only once.

**Use:** see [CLI Reference](../../operations/cli-reference/index.md#sign-in-to-the-api-data-center).

**Remove:** the same page, **Revoke**. Admins see all tokens in **System > Administering personal access tokens**.

Rules for everyone, in `<install>/bin/setenv.sh`, inside `JVM_SUPPORT_RECOMMENDED_ARGS`:

| Setting | Does |
|---|---|
| `-Datlassian.pats.eternal.tokens.enabled=false` | Every token needs an end date |
| `-Datlassian.pats.max.tokens.expiry.days=90` | At most 90 days. The default is 365 |

They count only for **new** tokens. Restart each node after the change.

**Good habits:** an own account for each script, with few rights. The token in a file that only the script can read, or in a secrets manager. Never in Git.

## API Tokens in Cloud

Create them in your [Atlassian account](https://id.atlassian.com/manage-profile/security/api-tokens). They have an end date, and you can limit their scopes. Use them with your e-mail address. See the [Cloud examples](../../operations/cli-reference/index.md#cloud).

## Passwords for Scripts

Avoid them. After some wrong tries, Jira shows a CAPTCHA for the account, and then the script fails until a person signs in on the web page.

## Verify

```bash
curl -s -o /dev/null -w '%{http_code}\n' https://jira.example.com/rest/api/2/myself     # 401 without a token
```

- Private window: Jira sends you to the sign-in service, and back
- A person who left can't sign in, **and their tokens don't work**
- You tested the emergency way, and wrote down where the password is

## See also

- [Access Control](../access-control/index.md)
- [Integrations](../../architecture/integrations/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md#people-cant-sign-in)
