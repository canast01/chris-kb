---
tags:
  - operations
  - security
description: "Daily CyberArk tasks step by step: create a Safe, add an account, give access, reset a password, unlock a user, end a session and remove an account."
---
# CyberArk — Procedures

<div class="kb-summary">
The most common tasks in CyberArk, step by step.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: right
s: "Create a Safe"
m: "Add groups"
a: "Add an account"
v: "Verify"
c: "Change"
s -> m -> a -> v -> c
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

## Before you begin

- **Access:** rights on the Safe that you work with. To create Safes, the right *Add Safes*
- **Changes:** a password change happens on the real system. Try it with a test account first
- **Names:** replace anything in `<angle_brackets>` with your own value

## Create a Safe

A Safe is a folder for accounts. **Access is given for the whole Safe,** so put only accounts together that the same people need.

1. **Policies > Safes > Create Safe**.
2. Give it a name that follows your rules, for example `<team>-<system>-<environment>`.
3. Choose the CPM that manages the passwords.
4. Choose how long old passwords are kept.
5. Add **groups** as members, and not single people. The [permission table](../../security/access-control/index.md#rights-on-a-safe) helps.

## Add an Account

1. **Accounts > Add account**.
2. Choose the system type, the platform and the Safe.
3. Enter the address, the user name and the current password.
4. Click **Verify**, and wait until it worked.
5. Click **Change** only when you know **everything** that uses this password.

!!! warning "Service accounts"
    Windows services, scheduled tasks, app pools and scripts keep their own copy of the password. If the CPM changes it and they have the old one, they stop, or lock the account. Add them to CyberArk as *service accounts* first, or turn off automatic changes for this account.

## Set a New Password Now

For example, after someone leaves, or when a password was seen by others.

1. Open the account, and click **Change**.
2. Choose a random password by the CPM.
3. Wait some minutes, and look at the status.

Do this for **every** account whose password the person could see.

## Bring a Password Back in Step

Use **Reconcile** when CyberArk has the wrong password. Another account with more rights then sets a new one.

1. Find out **why** it's wrong. Did someone change it by hand? If nobody knows, tell your security team.
2. Check that a reconcile account is set, on the platform or on the account.
3. Click **Reconcile**.

The reconcile account should have only the rights to reset these passwords. **Don't use a domain administrator.** Keep it in its own Safe that only the CPM can use.

## Let the CPM Manage an Account Again

After too many errors, the CPM stops managing an account.

1. In **Accounts**, open the view **Accounts disabled by CPM**.
2. Read the error, and solve it.
3. Click **Resume**, and then **Verify**.

If you only click *Resume*, it soon stops again.

## Unlock a User

After 5 wrong passwords (the default), CyberArk locks a user on that station.

1. **First find out where the wrong passwords came from.** It could be an attack, or a script with an old password.
2. In the PrivateArk Client: **Tools > Administrative Tools > Users and Groups**.
3. Select the user, then **Trusted Net Areas > Activate**.

People from Active Directory can also be locked **there**. Then unlock them in Active Directory.

## End a Session

1. Open **Monitoring**, and find the live session.
2. Open it, and click **Terminate**. If it's set up, you can also **Suspend** it.
3. If you think that it was an attack: keep the recording, change the password, and call your security team.

You need the right to do this. It's best tested before you need it.

## Give Access for a Short Time

- Add the person or group as a member of the Safe **with an end date**
- Or let them ask each time: turn on *dual control* in the [Master Policy](../../security/access-control/index.md#the-master-policy)

## Remove an Account

1. Is the system really gone, or does something still use the account?
2. If the system stays: change the password first, and disable the account there.
3. Delete it in CyberArk. Old versions stay for the time that you set on the Safe.

## Verify

- The account's status shows success, with the right time
- A person with access can connect. **A person without access can't even see it**
- Everything that uses the password still works
- The Safe's log shows who did what

## See also

- [Common issues](../../troubleshooting/common-issues/index.md)
- [Scripts](../scripts/index.md)
- [Vendor: disable and resume management](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/disabling-automatic-account-management.htm)
