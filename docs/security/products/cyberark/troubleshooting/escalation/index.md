---
tags:
  - security
  - troubleshooting
description: "When to call vendor support for CyberArk (now Idira), how urgent the case is, what to collect first, and what never to do with a broken Vault."
---
# CyberArk — Escalation

<div class="kb-summary">
When to call support, what to collect, and what to leave alone.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: right
a: "Is it an attack?"
s: "Security team first"
b: "Is the Vault down?"
c: "Call support by phone"
d: "Open a case online"
a -> s: "yes"
a -> b: "no"
b -> c: "yes"
b -> d: "no"
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- **Access:** an account for the vendor's support portal. **Test it before you need it**
- **Changes:** collecting logs changes nothing. Don't restart or repair a Vault on your own
- **Names:** replace anything in `<angle_brackets>` with your own value

## How Urgent Is It?

| Level | Example | Do |
|---|---|---|
| **1. Critical** | No Vault is active. Nobody gets a password | **Call,** and open a case |
| **1. Critical** | Both Vaults are active, or a key is lost | **Call.** Don't restart anything |
| **2. High** | No sessions, or no password changes, for everyone | Open a case at once |
| **3. Medium** | One server or one platform has a problem | Open a case |
| **4. Low** | A question | Open a case, or ask in the community |

How fast they must answer is in **your contract**.

**If you think that it's an attack,** call your security team first. Keep all logs and recordings, and don't clean up.

## Before You Call

- [ ] Is it really CyberArk, or the network, Active Directory, or the target system?
- [ ] [Which Vault is active?](../diagnostics/index.md#2-which-vault-is-active)
- [ ] Is there an answer in [Common issues](../common-issues/index.md) or [Error codes](../known-issues.md)?
- [ ] What changed last: update, certificate, firewall, password?

## Collect

1. **Versions** of all parts: **System Health** in the PVWA.
2. **Vault logs:** on the Vault, in the *Server* folder, as an administrator:

    ```bat
    CAVaultManager CollectLogs
    ```

3. **Other logs:** see [where they are](../diagnostics/index.md#4-read-the-log). Only for the time of the problem.
4. A picture of **System Health**.
5. A short timeline:

    ```text
    Versions:        Vault 14.6, PVWA 14.6, CPM 14.6, PSM 14.6
    Since:           2026-12-01 09:30 UTC
    Last time OK:    2026-12-01 08:00 UTC
    Who:             everyone / one group / one account
    Error:           ITATS004E ... (the whole line)
    Active Vault:    main / DR
    Changed before:  Windows update on the PVWA at 08:30 UTC
    Done so far:     checked services and port 1858. Nothing restarted
    ```

## Open the Case

1. Since 16 November 2026, support is at [support.paloaltonetworks.com](https://support.paloaltonetworks.com/). The old CyberArk portal isn't used for new cases.
2. Choose the self-hosted PAM product, the version and the level.
3. Paste the timeline, and upload the logs that you checked.
4. **For level 1, also call.** Take the phone number from the portal, and keep it on paper too.

## Don't Do This

| Don't | Why |
|---|---|
| Start the main Vault while the DR Vault is active | Both would change passwords. You can't put that back together |
| Restart a Vault when the server key is missing | It won't start again |
| Delete files on the Vault or the PSM to make space | They can be passwords or recordings |
| Repair the database, or restore a backup, on your own | You can lose the newest passwords |
| Change `DBParm.ini` or the firewall "to test" | The Vault may not start, or is open to attacks |
| Give a CyberArk user domain administrator rights | It doesn't solve the problem, and helps an attacker |

## While You Wait

- Get urgent passwords from your [emergency store](../../security/access-control/index.md#emergency-access). Write down which ones, and change them afterwards
- Tell the users what works, and when you'll tell them more
- Write down everything that you do, with the time

## Verify

- System Health shows every part connected, and exactly one Vault is active
- Sign-in, Verify, Change and Connect work
- The DR Vault gets its copies again, and the next backup worked
- You know the reason, and it's in the case

## See also

- [Diagnostics](../diagnostics/index.md)
- [Common issues](../common-issues/index.md)
- [Vendor: questions about the new name and support](https://live.paloaltonetworks.com/t5/idira-success-blogs/cyberark-is-now-idira-frequently-asked-questions/ba-p/1430244)
