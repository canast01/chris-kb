---
tags:
  - azure
  - identity
description: "Enterprise applications in Entra ID: set up single sign-on with SAML, who may use the app, automatic accounts, certificate renewal, and error codes."
---
# Enterprise Applications

<div class="kb-summary">
Here you connect software from other companies to your sign-in. People need no extra password, and lose access when they leave.

*Applies to: Microsoft Entra ID*
</div>

```d2
direction: right

u: "Person"
a: "Application"
e: "Entra ID"

u -> a: "1. opens"
a -> e: "2. who is this?"
e -> u: "3. signs in,\nsecond factor"
e -> a: "4. signed answer"
```

## Which method?

| Method | When |
|---|---|
| OpenID Connect | Modern apps. First choice |
| SAML | Many business applications |
| Password-based | Only if the app can do nothing else. Entra ID fills in a saved password |
| Linked | Only a tile with a link |
| Application Proxy | Web applications in your own network, without opening a port |

## Set up SAML

1. **Enterprise applications** → **New application**. Search in the gallery first: it has instructions for thousands of apps.
2. **Single sign-on** → **SAML**.
3. Enter the **Identifier** and the **Reply URL** that the application's manufacturer gives you, exactly.
4. Decide what identifies a person. An email address can change, for example after a marriage. An unchangeable ID is safer.
5. Give the application the **metadata address** of Entra ID. Then it can fetch new certificates itself, if it supports that.
6. Assign a test group, and use **Test**.
7. **Keep one local administrator in the application**, with the password in a safe place. Otherwise you can't get in if single sign-on is broken.

## Who may use it?

**Properties** → **Assignment required: Yes**. Otherwise everybody in your directory can sign in, including guests.

Then assign **groups** under **Users and groups**. That needs P1. Nested groups don't work here: only direct members get access.

## Create accounts automatically

With **Provisioning**, Entra ID creates, changes and turns off accounts in the application. That matters most when somebody leaves.

1. Begin with **Provision on demand** for one person.
2. Check the mapping of the fields.
3. Set the scope to "only assigned users and groups".
4. Turn on the protection against accidental deletions, with a low number.
5. Turn it on, and read the **Provisioning logs** after the first run.

After that, it runs about every 40 minutes. If there are too many errors, it goes into **quarantine** and runs rarely. So enter an email address for errors.

## The certificate expires

The SAML certificate is valid for **three years**. If it expires, nobody can sign in.

1. Enter a **group address** as the notification email, not a single person. Entra ID writes 60, 30 and 7 days before.
2. Create a new certificate. It stays **inactive**.
3. Agree on a time with the team of the application.
4. Upload it in the application, then make it active in Entra ID straight away. If the application can hold two certificates, there's no interruption.
5. Test in a private window.

Don't create the new certificate long after the old one has expired, and don't leave it lying around. If the active certificate has expired and an inactive valid one exists, Entra ID **uses the new one by itself**. An application that doesn't know it yet then refuses every sign-in.

All apps whose certificates end soon:

```bash
az ad sp list --all --query "[?preferredSingleSignOnMode=='saml'].{name:displayName, ends:keyCredentials[].endDateTime | join(', ', @)}" --output table
```

## Common problems

| Code | Meaning | Solution |
|---|---|---|
| `AADSTS50105` | Person isn't assigned | Add them to the group. Is the group nested? |
| `AADSTS700016` | Identifier doesn't match | Compare both sides, also `/` at the end |
| `AADSTS50011` | Reply URL doesn't match | The same |
| `AADSTS75011` | The application asks for a password sign-in, but the person used something else | The application should leave out `RequestedAuthnContext` |
| Entra ID says OK, the application doesn't | Wrong certificate, name or clock | Read the log of the application |

## Sources

- [Single sign-on](https://learn.microsoft.com/entra/identity/enterprise-apps/what-is-single-sign-on)
- [Manage SAML certificates](https://learn.microsoft.com/entra/identity/enterprise-apps/tutorial-manage-certificates-for-federated-single-sign-on)
- [Automatic accounts](https://learn.microsoft.com/entra/identity/app-provisioning/user-provisioning)

## See also

- [App Registrations](../app-registrations/index.md)
- [Groups](../groups/index.md)
