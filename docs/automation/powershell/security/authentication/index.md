---
tags:
  - powershell
  - security
description: "How PowerShell remoting checks who you are, how to solve the second hop problem safely, and how scripts get their passwords."
---
# PowerShell — Authentication

<div class="kb-summary">
How PowerShell checks who you are, and how scripts get their passwords.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1 where noted*
</div>

```d2
direction: right
a: "Your computer"
b: "Server B"
c: "File share C"
a -> b: "Kerberos: works"
b -> c: "Second hop: denied"
```

!!! note "What was checked"
    The facts come from [Microsoft's PowerShell documentation](https://learn.microsoft.com/en-us/powershell/), read in December 2026. The commands and scripts were **not run**. Test them on a test server first.

## Before you begin

- **Access:** your own account. Changing delegation needs rights on the computer objects in Active Directory
- **Changes:** test on a test server first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## Which Login Do You Use?

| Login | When | Is the server checked? |
|---|---|---|
| Kerberos | Same domain, and you use the server's **name** | Yes |
| NTLM over HTTPS | Outside the domain, or with an IP address | Yes, by its certificate |
| NTLM over HTTP | Only if the server is in `TrustedHosts` | **No** |
| SSH with a key | Linux, or mixed systems | Yes, by its host key |
| Basic over HTTP | **Never.** Nothing is encrypted | No |

With Kerberos and NTLM, everything after the login is encrypted, also on port 5985.

### `TrustedHosts` Isn't What It Sounds Like

It doesn't make a server safe. It says: *"don't warn me that nobody checked this server"*. A false server could then answer.

```powershell
Get-Item -Path WSMan:\localhost\Client\TrustedHosts
```

It should be empty. If it holds `*`, clean it up:

```powershell
Clear-Item -Path WSMan:\localhost\Client\TrustedHosts
```

Use [HTTPS](../../operations/procedures/index.md#remoting-over-https) for the servers that need it.

## The Second Hop

You're connected to server B. From there you open a file on server C, and get **Access denied**. But you do have the rights.

Why? Server B knows who you are, but it doesn't have your password. So it can't log in to C for you. This is a protection.

Try these, from top to bottom:

1. **Avoid it.** Get the file from your own computer, and send it to B:

    ```powershell
    $session = New-PSSession -ComputerName <server_b>
    Copy-Item -Path '\\<server_c>\<share>\<file>' -Destination 'C:\Temp\' -ToSession $session
    ```

2. **Let C trust B.** This is resource-based delegation. No password is stored:

    ```powershell
    $b = Get-ADComputer -Identity '<server_b>'
    Set-ADComputer -Identity '<server_c>' -PrincipalsAllowedToDelegateToAccount $b
    ```

    This **replaces** the list. Read it first with `Get-ADComputer -Identity '<server_c>' -Properties PrincipalsAllowedToDelegateToAccount`, and give all the servers that you need. It can take 15 minutes. It works for file shares, but not for another PowerShell session from B to C.

    Whoever controls B can now act on C as the users who log in to B. Use it only for servers that you protect equally well.

3. **Use a JEA endpoint** on B that runs as a managed account with rights on C.

**Don't use CredSSP for this.** It leaves your password on server B. If someone has broken into B, they have your account too.

## Passwords for Scripts

From best to worst:

1. **No password.** The scheduled task runs as a [managed account](../../operations/procedures/index.md#run-a-script-on-a-schedule), and the target system knows this account. In Azure, use a managed identity
2. **A secrets manager.** The script gets the password at the start. See [CyberArk](../../../../security/products/cyberark/index.md), or your cloud's service
3. **An encrypted file** on the server. See [Encryption](../encryption/index.md#keep-a-password-in-a-file)

Never put a password in the script, in the arguments of a task, or in Git.

### `Get-Secret`

The `SecretManagement` module gives you the same command for different vaults:

```powershell
Install-PSResource -Name Microsoft.PowerShell.SecretManagement, Microsoft.PowerShell.SecretStore -Scope CurrentUser
Register-SecretVault -Name Local -ModuleName Microsoft.PowerShell.SecretStore -DefaultVault
Set-Secret -Name '<name>'
Get-Secret -Name '<name>'
```

`Set-Secret` asks for the value, so it isn't in your history. `SecretStore` is a vault in your own profile, with its own password. It's good for your computer. For servers, connect a real secrets manager.

Microsoft calls both modules finished. They get security fixes, but no new features.

## Ask for a Password

```powershell
$credential = Get-Credential -UserName '<DOMAIN>\<user>'
Invoke-Command -ComputerName <server> -Credential $credential -ScriptBlock { whoami }
```

## Verify

```powershell
Get-Item -Path WSMan:\localhost\Client\TrustedHosts
Get-Item -Path WSMan:\localhost\Service\Auth\Basic
Get-WSManCredSSP
klist
```

- `TrustedHosts` is empty, `Basic` is `false`, and CredSSP isn't set up
- After you connect by name, `klist` shows a ticket for the server

## See also

- [Encryption](../encryption/index.md)
- [Access control](../access-control/index.md)
- [Microsoft: the second hop](https://learn.microsoft.com/en-us/powershell/scripting/security/remoting/ps-remoting-second-hop)
