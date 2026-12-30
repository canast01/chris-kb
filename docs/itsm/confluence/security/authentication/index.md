---
tags:
  - confluence
  - security
  - sso
  - tokens
search:
  boost: 1.5
description: "Set up sign-in for Confluence: SAML and OpenID Connect, two-step verification, personal access tokens, basic sign-in off, and emergency access."
---
# Confluence — Authentication

<div class="kb-summary">
How people and scripts sign in to Confluence, and how to get back in if it fails.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
p: "Person"
c: "Confluence"
i: "Sign-in service\nEntra ID, Okta"
s: "Script"
p -> c: "1"
c -> i: "2 who is this?"
i -> c: "3 signed answer"
s -> c: "token"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** system administrator. For single sign-on, also an admin of your sign-in service
- **Changes:** a mistake can lock everyone out. **Prepare the [way back](#emergency-access) first**
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

## Which Way?

| Who | Data Center | Cloud |
|---|---|---|
| People | Single sign-on with a second factor | Single sign-on with Atlassian Guard |
| Scripts | Personal access token | API token with only the needed scopes, or OAuth 2.0 |
| Emergency | One local administrator | One admin outside the sign-in service |

## Single Sign-On

Confluence supports SAML and OpenID Connect.

**Before:** HTTPS works, the base URL starts with `https://`, and all clocks are right.

1. **General Configuration > Authentication methods > Add configuration**
2. Choose **SAML single sign-on** or **OpenID Connect single sign-on**
3. In the sign-in service, create an app for Confluence. Copy the addresses from Confluence's page
4. Copy back: issuer, address and certificate
5. The value that identifies the person (*NameID*) must be **exactly the username in Confluence**
6. From 11.0, Confluence can sign its requests: select **Sign requests**, and give the certificate to the sign-in service
7. Save, but **keep the login form visible** for now
8. Test in a private window, with a normal person and an administrator. Keep your own admin window open
9. Only then hide the login form

!!! warning "The certificate has an end date"
    When it ends, nobody can sign in. Put the date in your calendar.

Single sign-on only says **who** someone is. Groups and rights still come from your directory. Source: [Atlassian's guide](https://confluence.atlassian.com/enterprise/saml-single-sign-on-for-atlassian-data-center-applications-857050705.html).

## Turn Off Basic Sign-In

After single sign-on works, close the old way: name and password.

1. **Authentication methods:** at the default method, choose **Actions > Edit**, and clear **Show default login form**
2. On the same page, turn off **Allow basic authentication on API calls**

!!! warning "Scripts with a password stop working"
    Find them first in the access log, and give them tokens. You can also make exceptions for some systems.

Source: [disabling basic authentication](https://confluence.atlassian.com/enterprise/disabling-basic-authentication-1044776464.html).

## Two-Step Verification

If you don't have single sign-on, use Confluence's own second step: a six-digit code from an app on the phone.

- Each person: **User profile > Two-step verification**. Keep the recovery key in a safe place
- Force it for administrators, in `setenv.sh`: `-Datlassian.authentication.2sv.enforcement.enabled=true`
- Force it for everyone, from Confluence 10.1: `-Datlassian.authentication.2sv.enforcement.all.users.enabled=true`

Test it first: apps from other companies may not work with it. Source: [two-step verification](https://confluence.atlassian.com/enterprise/manage-two-step-verification-for-your-atlassian-account-1384125346.html).

## Emergency Access

Plan this **before** you need it:

- One local administrator in the internal directory, with a long password in the vault
- Know how to show the login form again if the sign-in service is down. [Atlassian describes the ways](https://confluence.atlassian.com/confkb/enable-default-login-page-to-bypass-saml-in-confluence-data-center-957972845.html)

**No administrator can sign in any more?** Use recovery mode (Confluence 9.0 and later):

1. Take the node out of the load balancer
2. In `<install>/bin/setenv.sh`, add to `CATALINA_OPTS`: `-Datlassian.recovery.password=<temporary_password>`
3. Restart. Find the name that Confluence made for you:

    ```bash
    sudo grep 'Recovery admin username' /var/atlassian/application-data/confluence/logs/atlassian-confluence-security.log | tail -1
    ```

4. Sign in with this name and the temporary password. Repair the real account
5. Sign in with the **real** account
6. **Remove the setting, and restart again.** Until then, there's a second way in

Source: [recovery mode](https://confluence.atlassian.com/doc/restore-passwords-to-recover-admin-user-rights-158390.html).

## Personal Access Tokens

For scripts in Data Center. A token has **all rights of its owner**.

- **Create:** your picture > **Settings > Personal access tokens > Create token**. Give it a name and an **end date**. You see the token only once
- **Use:** `Authorization: Bearer <token>`. See [CLI Reference](../../operations/cli-reference/index.md#sign-in-without-showing-the-token)
- **End:** the same page, **Revoke**. A script can't make a token for another person

Rules:

1. Each script has its own account with few rights, and its own token
2. Keep the token in a vault, or in a file with `chmod 600`. Never in Git or on a page
3. **Changing a token:** create the new one, put it into the script, test it, and only then revoke the old one. Do it by hand. The script on the old page deleted tokens by the beginning of their name, so it could hit the wrong ones

Source: [personal access tokens](https://confluence.atlassian.com/enterprise/using-personal-access-tokens-1026032365.html).

## Passwords

If people use local accounts: **General Configuration > Security Configuration** and the password policy. By default, there are **no** rules. After three wrong tries, Confluence shows a CAPTCHA. Scripts are then blocked too, until the person signs in on the web page.

## Verify

```bash
curl -s -o /dev/null -w '%{http_code}\n' -u <user> https://confluence.example.com/rest/api/user/current
```

`curl` asks for the password. After you turned off basic sign-in, the answer must be **403**.

- A normal person can sign in, and a person who left can't
- The emergency account works. Test it twice a year

## See also

- [Access Control](../access-control/index.md)
- [Hardening](../hardening/index.md)
- [Integrations](../../architecture/integrations/index.md)
