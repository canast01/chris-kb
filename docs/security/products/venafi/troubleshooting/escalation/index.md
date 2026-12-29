---
tags:
  - security
  - troubleshooting
search:
  boost: 1.5
description: "Open a support case for Venafi: the new Palo Alto Networks portal, which product to choose, what to send, and what to do while you wait."
---
# Venafi Vendor Support

<div class="kb-summary">
How to open a case with the vendor, and what to send.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
e: "Problem"
w: "Certificates that\nend soon: do them\nby hand"
c: "Collect details"
s: "Check for secrets"
p: "Open a case"
e -> w
e -> c -> s -> p
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- **Access:** an account in the support portal of Palo Alto Networks. **Make it now**, and not during an outage
- **Changes:** none
- **Names:** replace anything in `<angle_brackets>` with your own value

## First: Which Certificates End Soon?

If Venafi is down, your certificates still work **until they end**. So you mostly have time.

1. Take the newest [expiry report](../../operations/scripts/index.md#expiry-report). Keep a copy outside of Venafi for this reason.
2. Renew the most urgent ones by hand at the CA.
3. Write down what you did, so Venafi can learn about them later.

## Open a Case

!!! warning "The portal has changed"
    Since 16 November 2026, you open cases only in the [Palo Alto Networks support portal](https://support.paloaltonetworks.com). You can't open one by email any more. The old Venafi and CyberArk portals aren't used for this.

1. Sign in, and click **Create a Case > Technical Case**.
2. Choose **Cloud Delivered Security Services**.
3. Choose **Machine Identity Security (Formerly Venafi CM-Self-Hosted)**.
4. Say how many systems and people have the problem, and which certificates end when.
5. Is production down? Choose the highest severity, and call too. The phone number is in the portal.

How fast they must answer depends on **your contract**.

## What to Send

- Version, number of servers, Windows and SQL Server version
- The exact error, the stage number, the time and time zone
- Which CA or which type of server
- What changed before it started
- What you tried, and what happened
- The [logs from Diagnostics](../diagnostics/index.md#collect-details-for-support)

## Check for Secrets First

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

**Never send** the exported software key, the database, a private key or a token.

## Who Else Can Help?

| Problem | Ask |
|---|---|
| The CA refuses the request | The CA team, or the support of the CA |
| Database slow or down | The database team |
| The device refuses the login | The team that owns the device |
| Someone may have stolen a key | **Your security team, at once** |

## Verify

- You have a case number, and the case has the right product and severity
- Someone looks at the certificates that end soon while you wait

## See also

- [Diagnostics](../diagnostics/index.md)
- [Vendor: the move to the new portal](https://live.paloaltonetworks.com/t5/idira-success-blogs/former-venafi-customers-the-idira-to-palo-alto-networks/ba-p/1430443)
- [Vendor: support dates of each version](https://knowledgebase.paloaltonetworks.com/KCSArticleDetail?lang=en_US&id=kA1hj00000014UjCAI)
