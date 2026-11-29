---
tags:
  - netapp
  - security
description: "How to manage SnapCenter sign-in, MFA, stored credentials and plug-in accounts."
---
# SnapCenter — Authentication

<div class="kb-summary">
How to manage SnapCenter sign-in, MFA, stored credentials and plug-in accounts.

*Applies to: NetApp SnapCenter 6.2*
</div>
![SnapCenter — Authentication](../../../../../assets/storage-netapp-snapcenter-security-authentication.svg)

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

---

## Users and roles

SnapCenter uses existing Active Directory users and groups. **It doesn't create them.** Give
them roles and access to only the resources they need. See
[Access Control](../access-control/).

## Multi-factor authentication (MFA)

NetApp's guide uses **AD FS** and PowerShell. Follow the whole guide for your version:
[turn on MFA](https://docs.netapp.com/us-en/snapcenter/install/enable_multifactor_authentication.html)

- You need a CA certificate. The SnapCenter and AD FS servers must have matching clocks.
- The main commands are `New-SmMultifactorAuthenticationMetadata` and
  `Set-SmMultiFactorAuthentication`. Use `Get-SmMultiFactorAuthentication` to check it.
- NetApp's steps **turn off certificate revocation checks** for SnapCenter in AD FS. Ask
  your security team to review this first.
- Update both sides after certain changes, such as renewing a certificate or disaster
  recovery. NetApp's guide explains which ones.

!!! danger "Plan how you'll get back in"
    Don't count on the local `admin` account. NetApp's MFA steps **don't say it will work
    if MFA sign-in fails**. With F5, MFA blocks access to each server's own web page.
    Agree on a recovery plan with NetApp, and test it **before** you turn MFA on.

## Passwords and stored credentials

- Enter passwords when asked, or load them from your vault. **Don't type them in commands.**
- Use separate accounts for ONTAP and for plug-in installs, with only the access they need.
- If you change a storage password, update it in SnapCenter too. Otherwise, scheduled
  backups, backups you start by hand and restores can fail.
- The SQL Server plug-in needs **sysadmin** rights, so protect that account carefully.

## Linux plug-in accounts

Use NetApp's guide for your plug-in and version. **Don't use the old sudo rules.** They let
an account run `mount`, `fdisk` and other powerful commands as root without a password.
If you added them, ask NetApp what your plug-in needs before you change them, because
removing them could stop backups.

## REST API sign-in

Keep certificate checks on. Don't put passwords or tokens in commands or logs. Use the
[REST API notes](../../operations/cli-reference/#rest-api).

Sources: [roles and users](https://docs.netapp.com/us-en/snapcenter/get-started/rbac-snapcenter.html),
[credentials](https://docs.netapp.com/us-en/snapcenter/install/concept_svm_connections_and_credentials.html) and
[storage connections](https://docs.netapp.com/us-en/snapcenter/install/task_add_storage_systems.html)

---

## See also

- [Snapcenter — Access Control](../access-control/)
- [Snapcenter — Hardening](../hardening/)
- [Snapcenter — Encryption](../encryption/)
