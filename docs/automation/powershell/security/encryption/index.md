---
tags:
  - powershell
  - security
description: "What PowerShell encrypts by itself and what it does not: remoting, web calls, saved passwords, SecureString on Linux, and encrypted files."
---
# PowerShell — Encryption

<div class="kb-summary">
What PowerShell encrypts by itself, and what you must do.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1 where noted*
</div>

```d2
direction: right
p: "Password"
e: "Encrypted\nfile"
s: "Script"
p -> e: "Public key"
e -> s: "Private key"
```

!!! note "What was checked"
    The facts come from [Microsoft's PowerShell documentation](https://learn.microsoft.com/en-us/powershell/), read in December 2026. The commands and scripts were **not run**. Test them on a test server first.

## Before you begin

- **Access:** your own account. For the certificate, an administrator of the server
- **Changes:** test on a test server first. If you lose a private key, you can never read the file again
- **Names:** replace anything in `<angle_brackets>` with your own value

## What Is Encrypted?

| What | Encrypted? |
|---|---|
| Remoting on 5985, with Kerberos or NTLM | Yes, after the login |
| Remoting on 5986 | Yes, all of it |
| Remoting on 5985 with Basic login | **No** |
| `Invoke-RestMethod` with `https://` | Yes |
| A password saved with `Export-Clixml` on Windows | Yes |
| The same on Linux or macOS | **No.** Anyone who gets the file can read it |
| Transcripts and logs | **No** |

## Keep a Password in a File

Use this only if you can't use a managed account or a secrets manager.

### For Your Own Account, on Windows

```powershell
Get-Credential | Export-Clixml -Path "$HOME\<name>.xml"
$credential = Import-Clixml -Path "$HOME\<name>.xml"
```

Only **you**, on **this computer**, can read it. So a scheduled task with another account can't. And someone who can run programs as you can read it too.

### For a Scheduled Task

Encrypt it with a certificate. Then you can prepare the file, and only the task's account can read it.

1. Get a certificate from your CA with the purpose **Document Encryption**. Put it in the computer's store on the server.
2. In `certlm.msc`, right-click it, choose **All Tasks → Manage Private Keys**, and give **Read** to the task's account only.
3. Create the file. You're asked for the password:

    ```powershell
    $value = Read-Host -Prompt 'Password' -MaskInput
    Protect-CmsMessage -To '<thumbprint>' -Content $value -OutFile 'C:\Automation\<name>.cms'
    Remove-Variable -Name value
    ```

4. In the script:

    ```powershell
    $secure = Unprotect-CmsMessage -Path 'C:\Automation\<name>.cms' | ConvertTo-SecureString -AsPlainText
    $credential = [pscredential]::new('<user>', $secure)
    ```

Both need PowerShell 7. Administrators of the server can always get to the password. Before the certificate ends, encrypt the file again with the new one.

## `SecureString` Is Weaker Than It Sounds

- On Linux and macOS, its content isn't encrypted
- On Windows, any program that runs as you can read it
- Microsoft advises against it for new programs

Still use it where a command asks for it. It keeps the password off the screen and out of simple logs. Just don't treat it as protection for a file.

## Web Calls

```powershell
Invoke-RestMethod -Uri 'https://<server>/<path>' -TimeoutSec 30
```

If you get a certificate error, **don't turn the check off** with `-SkipCertificateCheck`. Your token could go to a false server. Install your company's CA certificate instead:

```powershell
Import-Certificate -FilePath .\company-ca.cer -CertStoreLocation Cert:\LocalMachine\Root
```

First compare its thumbprint with the one from your PKI team. From now on, this computer trusts everything that this CA signs.

In Windows PowerShell 5.1, an old setting can stop TLS 1.2. The better fix is the [.NET setting for the whole computer](https://learn.microsoft.com/en-us/dotnet/framework/network-programming/tls), and not a line in every script.

## Logs and Transcripts

They can hold passwords in plain text.

- Give only a few people access
- Send them to a central log server
- With [Protected Event Logging](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_logging_windows), Windows encrypts what PowerShell writes to the event log. The private key must **not** be on the servers that write the logs

## Verify

- The task's account can read the encrypted file. Another normal account can't
- There's no password in your scripts, tasks, transcripts or Git history
- No script turns off the certificate check:

    ```powershell
    Get-ChildItem -Path C:\Automation -Recurse -Include *.ps1, *.psm1 |
        Select-String -Pattern 'SkipCertificateCheck|SkipCACheck|SkipCNCheck|ServerCertificateValidationCallback'
    ```

## See also

- [Authentication](../authentication/index.md)
- [Remoting over HTTPS](../../operations/procedures/index.md#remoting-over-https)
- [Hardening](../hardening/index.md)
