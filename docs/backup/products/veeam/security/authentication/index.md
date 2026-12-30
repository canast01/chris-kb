---
tags:
  - veeam
  - security
description: "Sign-in for Veeam Backup & Replication: accounts, MFA, service accounts, API applications, single sign-on, saved credentials and lock-out."
---
# Veeam — Authentication

<div class="kb-summary">
How do people and tools sign in to Veeam, and how do you make that safe?

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
p: "People"
t: "Scripts and\nmonitoring"
m: "Password\nand MFA"
a: "Own ID\nand secret"
v: "Backup server"
p -> m
m -> v
t -> a
a -> v
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** Backup Administrator
- **Changes:** who can sign in. **Keep one tested way in for emergencies**
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values

## Accounts

- Each person gets an **own account**. Don't share one
- Don't use accounts of the production domain. If that domain is taken over, the backups go with it
- On Windows, everyone in the local **Administrators** group is a Backup Administrator by default. First add single users in **Users & Roles** and try them. Then remove the group
- **On Windows, someone in the local Administrators group has full Veeam rights, whatever role you give them.** So take viewers and operators out of that group
- If a Veeam service runs as a normal account, that account can open the console with full rights. Veeam recommends **LocalSystem**
- The appliance has its own accounts: `veeamadmin`, and the *security officer* `veeamso` who approves risky changes. **Give these two to different people.** You can set up the security officer only during the first setup, not later
- Passwords on the appliance need at least 15 characters

## Turn On MFA

MFA asks for a code from an app on the phone.

1. First add **single users**. MFA doesn't work with groups: remove the groups from the list
2. Main menu > **Users & Roles** > **Security**
3. Select **Enable multi-factor authentication (MFA)**
4. Tell people: they set up the app at the next sign-in

If someone loses the phone: select the user, and choose **Reset MFA**. First check who's asking. **Call the person back on a known number.**

### What MFA Doesn't Cover

| Way in | With MFA? | What to do |
|---|---|---|
| Console and web UI | Yes | |
| PowerShell and REST API with a user name | **No.** An account with MFA can't use them | Own account, marked **This is a service account** |
| Enterprise Manager | No MFA of its own | Use SAML, and ask for MFA there |
| Remote Desktop to the backup server | Not by Veeam | Protect Windows separately, or turn Remote Desktop off |

## Scripts and Monitoring

**Version 13.2: use an application.** It has its own ID and a secret with an end date. It isn't a user, and can't open the console.

- Only a Backup Administrator can register one, and only in the **web UI**: **Configuration > Users & Roles > Applications > Add**
- Allowed built-in roles: Security Administrator, **Backup Viewer**, Incident API Operator. Or your own custom roles
- Veeam shows the secret **only once**. Put it in your password store
- You choose how long it's valid: 1, 3 or 6 months, 1 or 2 years. Write the end date down: a script stops working on that day
- **Rotate Secret** makes a new one. The old one stops **at once**, so change the script directly after

See [Scripts](../../operations/scripts/index.md) for an example. In older versions, use a separate user with the role Backup Viewer, marked as a service account.

**The PowerShell module always needs a Backup Administrator.** So for checks, the REST API is safer.

## Saved Passwords

Veeam stores accounts for vCenter, Windows, Linux and storage in the **Credentials Manager**.

- A Backup Administrator can use all of them. Holes in old builds let even a viewer read them. **Keep Veeam up to date**
- Give each account only the rights in [Veeam's list](https://helpcenter.veeam.com/docs/vbr/userguide/required_permissions.html). Don't use a domain admin for everything
- For Windows guests, a *group managed service account* (gMSA) is possible. Then there's no password to store
- For Linux, use the appliance or a one-time password, so that no SSH password is stored

To change a password: change it in the target system **and** in Credentials Manager. Then run one job for each account.

## If Nobody Can Sign In

1. Try from the backup server itself, with a local administrator
2. MFA code refused? **Check the clock** of the phone and of the server
3. Another Backup Administrator can reset the MFA
4. Still locked out? [Open a case](../../troubleshooting/escalation/index.md). Don't edit the database

## Check

- [ ] No groups and no shared accounts in **Users & Roles**
- [ ] MFA is on, and only real service accounts are left out
- [ ] An emergency account exists. It was tested, and its password is in a sealed place
- [ ] Every application secret has an owner and an end date

## See also

- [Access Control](../access-control/index.md)
- [Hardening](../hardening/index.md)
