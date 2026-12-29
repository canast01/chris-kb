---
tags:
  - security
  - troubleshooting
search:
  boost: 1.5
description: "Fix common CyberArk problems: components that lose the Vault, failed password changes, locked users, PSM sessions that fail and missing recordings."
---
# CyberArk — Common Issues

<div class="kb-summary">
Find and fix the most common CyberArk problems.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: down
q: "Who has the problem?" {shape: diamond}
a: "Vault, network,\nor credential files"
b: "Sign-in, groups,\nor a locked user"
c: "The password, the\ntarget, or its firewall"
q -> a: "everyone"
q -> b: "one person"
q -> c: "one account"
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

## Before you begin

- **Access:** *View system health*, and administrator of the CyberArk servers
- **Changes:** looking at logs is safe. New credential files and reconciles aren't, so read the warnings
- **Names:** replace anything in `<angle_brackets>` with your own value

## Look Here First

1. **System Health** in the PVWA: is something disconnected?
2. The log of the part that has the problem:

| Part | Log |
|---|---|
| Vault | `italog.log`, in the *Server* folder |
| DR Vault | `PADR.log`, in the *PADR* folder |
| CPM | `pm.log` and `pm_error.log`, in *Password Manager\Logs*. Details for one account: *Logs\ThirdParty* |
| PVWA | `PVWA.App.log`, `CyberArk.WebSession.General.log`. The folder is in `web.config` under *LogFolder* |
| PSM | `PSMConsole.log`, `<session>.Recorder.log`, and the Windows event log |

3. Look for the error code in [Known issues and error codes](../known-issues.md).

**Remove names, addresses and passwords from logs** before you send them to anyone outside.

## The Vault Doesn't Answer

1. From the PVWA, test the network:

    ```powershell
    Test-NetConnection -ComputerName <vault> -Port 1858
    ```

2. On the Vault, is the service *PrivateArk Server* running? If not, read the last lines of `italog.log` **before** you start it.
3. **Did the DR Vault take over?** Check this first. If it's active, don't start the main Vault. See [Switch to the DR Vault](../../operations/backup-restore/index.md#switch-to-the-dr-vault).

| In the log | Do |
|---|---|
| The key can't be read | Is the media with the server key, or the HSM, connected? |
| The disk is full | Make space with vendor support. Don't delete files in the Vault folders |
| The database can't start | Call support. Don't try repairs on your own |

## A Part Cannot Sign In to the Vault

You see `ITATS004E`, and the part is disconnected. Its credential file no longer matches the Vault.

1. Does the network work, port 1858?
2. Is its user locked? See [Unlock a user](../../operations/procedures/index.md#unlock-a-user).
3. If neither helps, make a new file. For the **CPM** or **PVWA**:

    1. Stop its services. For the PVWA, that's IIS.
    2. In **System Health**, choose the part, then **Restore connectivity**. Set a new password. **Choose the right user,** or you disconnect another server.
    3. On the server, open a command prompt as administrator. For the CPM, go to `Password Manager\Vault`, and run `CreateCredFile.exe user.ini`. For the PVWA, go to its `Env` folder, and use `appuser.ini`.
    4. Use the options from the [vendor's page](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/systemhealth.htm) for your part. If you leave out the password, the tool asks for it. Then it isn't in the command history.
    5. Start the services, and look at System Health.

For the **PSM**, the button doesn't work. The same vendor page has a link to the steps for it.

If this happens again and again, find the reason. Often it's a server that was restored from an old copy, or two servers with the same user.

## A Password Change Fails

1. Open the account, and read the **whole** error. The part at the end comes from the target system.
2. Click **Verify**. Does the password in CyberArk still work?

| Problem | Check |
|---|---|
| No connection | From the CPM: can it reach the address and port? |
| Wrong password | Did someone change it by hand? Then [reconcile](../../operations/procedures/index.md#bring-a-password-back-in-step) |
| The new password isn't accepted | The platform's rules must match the target: length, characters, how soon it can change again |
| No rights | Some systems don't let a user change their own password. Use a reconcile account |
| Timeout | Is the target slow? Does it show an unexpected question or message at sign-in? |
| SSH host key changed | **Find out why before you accept the new key.** It could be a new server, or an attacker |

3. After the fix, click **Resume**, then **Verify**.

If **many** accounts fail at the same time, it's not the accounts. Look at the CPM, the reconcile account, and what changed last.

## A Person Can't Sign In

| Problem | Do |
|---|---|
| Only one person | Locked in CyberArk or in Active Directory? In the right group? |
| Everyone from Active Directory | Can the Vault reach a domain controller on 636? Did a certificate end? |
| Everyone with SAML | Did the identity provider's certificate change? Is the time on the PVWA right? |
| Everyone with RADIUS | Is the RADIUS server up? Did its secret change? |

## A Person Can Sign In, but Doesn't See the Account

1. Do they have *List accounts* on the Safe?
2. Were they added to the group just now? Then sign out and in again.
3. Is the account in another Safe?

## A PSM Session Doesn't Start

1. Can the **PSM** reach the target? Test from the PSM, and not from your PC.
2. Does **Verify** work for the account?
3. Does it fail for everyone, or on only one PSM?
4. Does the PSM have free Remote Desktop licenses?
5. Is a program blocked by *AppLocker*? Look in the event log, under *AppLocker*.
6. Look at `PSMConsole.log` at the time of the test.

Connecting around the PSM "just this once" means that there's no recording. If it must be, get approval, and change the password afterwards.

## A Recording Is Missing

- The session didn't go through the PSM. Check the [Master Policy](../../security/access-control/index.md#the-master-policy)
- It's still on the PSM, waiting to be copied. Look at the free disk space, and the connection to the Vault
- You don't have the right to see it
- It's older than your limit

**Don't delete files on the PSM** to make space. They may be the only copy.

## Call Support

Collect this first:

- The versions of all parts, and what changed last
- The exact time, and the whole error
- The logs from the Vault: `CAVaultManager CollectLogs`
- A picture of System Health

More in [Escalation](../escalation/index.md).

## See also

- [Known issues and error codes](../known-issues.md)
- [Diagnostics](../diagnostics/index.md)
- [Health checks](../../operations/health-checks/index.md)
