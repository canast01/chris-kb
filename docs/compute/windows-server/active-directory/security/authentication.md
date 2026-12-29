---
tags:
  - windows
  - security
description: "Active Directory authentication: Kerberos and NTLM, Protected Users, service accounts, delegation and password policy."
---
# Active Directory — Authentication

<div class="kb-summary">
How logins work, how to protect admin and service accounts, and how to move away from NTLM.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
u: "User logs in"
t: "DC gives a Kerberos ticket"
s: "User asks for a service"
k: "DC gives a service ticket"
v: "The service checks the ticket"
u -> t
t -> s
s -> k
k -> v
```

DC means domain controller.

!!! note "What was checked"
    The facts come from [Microsoft's Active Directory documentation](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview). Nothing here was run on a production domain.

## Before you begin

- **Access:** Domain Admin
- **Changes:** login changes can lock people out. Test with one account, and keep an emergency account
- **Names:** replace anything in `<angle brackets>` with your own value

## Kerberos or NTLM

| | Kerberos | NTLM |
|---|---|---|
| Used when | You connect by name, and the name is registered | You connect by IP address, or the name isn't registered |
| Safety | The good choice | Old, and easier to attack |

Check the tickets on a computer with `klist`. If a service only works with NTLM, look for a [missing SPN](../troubleshooting/common-issues.md#kerberos-fails).

## Find Out Who Still Uses NTLM

1. In a policy for the **Domain Controllers** OU, set **Network security: Restrict NTLM: Audit NTLM authentication in this domain** to **Enable all**
2. Read **Applications and Services Logs > Microsoft > Windows > NTLM > Operational** on the DCs
3. Fix the apps one by one: use names instead of IP addresses, and register the SPNs
4. Only then plan to block NTLM, with exceptions for what's left

Turn off the oldest kinds first. Set **LAN Manager authentication level** to **Send NTLMv2 response only. Refuse LM & NTLM**, after a test with old devices.

## Protected Users Group

Members get stronger protection, and there's no way to switch parts of it off:

- no NTLM, and no DES or RC4
- no delegation
- no login while the computer is offline
- a new login after 4 hours

!!! danger "Add one admin at a time"
    Microsoft warns that adding all your admins at once can lock out all of them. Keep the emergency account out of the group.

1. Change the account's password first, so that it has AES keys
2. In **Active Directory Users and Computers**, open the **Protected Users** group in the **Users** container, and add that one account
3. The person logs out and in again
4. Test everything that person does for a few days. Remote Desktop must use the server's **name**, not its IP address
5. Then add the next one

**Never add service accounts or computers.** Their logins would fail.

## Service Accounts

Use a **group managed service account (gMSA)**. AD makes a long password and changes it by itself.

1. Check for a root key. Create one only if there's none:

    ```powershell
    Get-KdsRootKey
    Add-KdsRootKey -EffectiveImmediately
    ```

    Despite the name, wait **10 hours** so that every DC has it.

2. Create the account, and say which servers may use it:

    ```powershell
    New-ADServiceAccount -Name "<gmsa>" -DNSHostName "<gmsa>.<domain>" `
      -PrincipalsAllowedToRetrieveManagedPassword "<server_group>"
    ```

3. Restart the servers, so that they see their new group. Then, on each one:

    ```powershell
    Install-ADServiceAccount "<gmsa>"
    Test-ADServiceAccount "<gmsa>"
    ```

4. Set the service to log in as `<DOMAIN>\<gmsa>$`, with an empty password

If an app can't use a gMSA, give it its own account with a random password of 25 characters or more, few rights, and no interactive login.

## Delegation

Delegation lets a server act as the user on another server. **Unconstrained** delegation is dangerous, because the server keeps the user's ticket. Find it:

```powershell
Get-ADComputer -Filter 'TrustedForDelegation -eq $true' | Select-Object Name
Get-ADUser -Filter 'TrustedForDelegation -eq $true' | Select-Object SamAccountName
```

DCs are normal in this list. For anything else, move to resource-based constrained delegation. Also set **Account is sensitive and cannot be delegated** on every admin account.

## Password Rules

- Long passwords matter more than strange characters
- Block known bad passwords, for example with [Entra Password Protection](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-password-ban-bad-on-premises)
- Use a second factor for admins, VPN and remote access
- Lock accounts after some wrong tries, but not too few. An attacker can lock everyone out on purpose

See [Set stricter password rules for a group](../operations/procedures.md#set-stricter-password-rules-for-a-group).

## Verify

- An admin in Protected Users can do their work, and `klist` shows only AES tickets
- `Test-ADServiceAccount` returns `True`
- The NTLM log gets shorter each month

## See also

- [Active Directory — Encryption](encryption.md)
- [Active Directory — Access control](access-control.md)
- [Protected Users (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group)
