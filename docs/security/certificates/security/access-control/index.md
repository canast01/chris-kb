---
tags:
  - security
description: "Who may manage an AD CS certificate authority, who may issue and revoke, how to turn on auditing, and which events to watch."
---
# Certificates — Access Control

<div class="kb-summary">
Who may do what on your certificate authority, and how to see what they did.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: down
a: "CA administrator\nchanges the CA"
m: "Certificate manager\nissues and revokes"
e: "Enroll\nasks for certificates"
u: "Auditor\nreads the logs"
ca: "Issuing CA"
a -> ca
m -> ca
e -> ca
ca -> u
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** CA administrator, and rights to edit Group Policy for auditing
- **Changes:** taking away rights can lock you out. Test with a second account, and keep an emergency account
- **Names:** replace anything in `<angle_brackets>` with your own value

!!! danger "A CA is as important as a domain controller"
    Whoever controls it can make a certificate for any user, and sign in as that user. Protect it the same way.

## The Roles

| Role | Permission on the CA | May do |
|---|---|---|
| CA administrator | *Manage CA* | Change settings, templates and permissions |
| Certificate manager | *Issue and Manage Certificates* | Approve, refuse and revoke |
| Requester | *Request Certificates* | Ask. The template decides if they get it |
| Auditor | Read the security log | Look, but not change |

- Give each role its own group, for example `PKI-CA-Admins` and `PKI-Cert-Managers`.
- One person shouldn't both ask **and** approve.
- By default, *Domain Admins*, *Enterprise Admins* and the local *Administrators* can manage the CA. Plan carefully before you change that.
- The people who can **edit templates** are just as powerful. Keep that group small too.

See [Microsoft's advice](https://learn.microsoft.com/windows-server/identity/ad-cs/secure-delegate-audit-certification-authority).

## See Who Has Rights

1. On the CA, open **Certification Authority**, right-click the CA, and choose **Properties > Security**.
2. Is there *Manage CA* or *Issue and Manage Certificates* for *Authenticated Users*, *Domain Users* or *Everyone*? **That's dangerous.** Remove it after a test.
3. Do the same for each template: `certtmpl.msc`, the template, then **Security**. Look for *Full Control*, *Write* and the **owner**.

## Turn On Auditing

You need **both** parts. With only one of them, there are no events.

1. **Windows:** in a Group Policy for the CA servers, go to **Computer Configuration > Policies > Windows Settings > Security Settings > Advanced Audit Policy Configuration > Audit Policies > Object Access**. Open **Audit Certification Services**, and select *Success* and *Failure*.
2. **The CA:**

```powershell
certutil -getreg CA\AuditFilter
certutil -setreg CA\AuditFilter 127
Restart-Service certsvc
```

The restart stops the CA for a moment. On a CA with a **large database**, full auditing can make each restart slow. Test that first.

3. Check that it works: ask for a test certificate, and look for the event.

## Events to Watch

| Event | What happened |
|---|---|
| 4870 | A certificate was revoked |
| 4882 | **The permissions of the CA changed** |
| 4885 | **The audit settings changed** |
| 4886, 4887, 4888 | A request came in, was issued, or was refused |
| 4890, 4892 | Settings of the CA changed |
| 4896 | **Rows were deleted from the database** |

```powershell
Get-WinEvent -FilterHashtable @{ LogName='Security'; Id=4870,4882,4885,4890,4892,4896 } -MaxEvents 50 |
    Format-List TimeCreated, Id, Message
```

Send these events to another system. On the CA itself, an attacker can delete them.

## Verify

- [ ] A certificate manager **can't** change the settings of the CA
- [ ] A normal user **can't** approve a request
- [ ] The events arrive in your log system
- [ ] Someone checks the groups every three months

## See also

- [Hardening](../hardening/index.md)
- [Revoke a certificate](../../operations/procedures/index.md#revoke-a-certificate)
- [Encryption](../encryption/index.md)
