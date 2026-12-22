---
tags:
  - networking
  - troubleshooting
search:
  boost: 1.5
description: "Find SMB problems step by step: name, port, sign-in, signing, share and NTFS rights, and slow copies, with the logs that help."
---
# SMB Troubleshooting

<div class="kb-summary">
The error text tells you the step: "path not found" is the network, "wrong password" is the sign-in, and "access is denied" is the rights.

*Applies to: Windows Server 2019 to 2025 · Windows 10 and 11 · Linux clients*
</div>

## Before you begin

- **One user, one computer, or everybody?** One user means rights or password. One computer means settings or network. Everybody means the server.
- **Collect:** the exact error with its number, the full path, the user name, and the time.
- **Don't change rights to test something.** First look at what is set.

---

## Find the step

```d2
direction: down

n: "Does the name resolve,\nand is port 445 open?" {shape: diamond}
n1: "DNS, network\nor firewall"
s: "Does the sign-in\nwork?" {shape: diamond}
s1: "Password, stored password,\nclock, or signing"
r: "Can the user open\nthe share?" {shape: diamond}
r1: "Share rights"
f: "Can the user open\nthe file?" {shape: diamond}
f1: "NTFS rights,\nor file is in use"
p: "Look at the speed"

n -> n1: "No"
n -> s: "Yes"
s -> s1: "No"
s -> r: "Yes"
r -> r1: "No"
r -> f: "Yes"
f -> f1: "No"
f -> p: "Yes"
```

```powershell
Resolve-DnsName fs01.corp.example.com
Test-NetConnection fs01.corp.example.com -Port 445
Get-SmbConnection
cmdkey /list
klist
```

## Error numbers

| Error | Meaning | First step |
|---|---|---|
| 53, `0x80070035` | Path not found | Name and port 445. On Windows 11 24H2 and Server 2025: [signing or guest access](#signing-and-guest-access) |
| 67 | Share name not found | `Get-SmbShare` on the server |
| 5 | Access is denied | [Rights](#access-is-denied) |
| 86, 1326 | Wrong password | Stored password: `cmdkey /list` |
| 1219 | Already connected as another user | `net use`, then disconnect that one |
| 1396 | Wrong target name | Name points to another server, or SPN is wrong |
| 1909 | Account is locked | Find the source first |
| 64, 59 | Connection was cut | Network, or restart of the server |

## Access is denied

On the server:

```powershell
Get-SmbShareAccess -Name Finance
icacls D:\Shares\Finance
```

1. Which groups does the user have? On the client: `whoami /groups`. A new group only appears after a new sign-in.
2. Is one of them in **both** lists?
3. Is there a Deny entry?
4. Use **Effective Access** in the advanced security settings. See [NTFS](../ntfs/index.md#what-can-this-user-really-do).

## Signing and guest access

Since Windows 11 24H2 and Windows Server 2025, connections to devices without signing fail. Windows doesn't allow shares without a password either.

```powershell
Get-WinEvent -LogName Microsoft-Windows-SMBClient/Security -MaxEvents 20 | Format-List TimeCreated, Id, Message
```

**Solution:** turn on signing on the storage device, and create an account with a password there. Update its firmware if the option is missing. Only if a device can't be replaced yet, make an exception on **one** computer and set an end date for it.

## Kerberos or NTLM?

```powershell
klist get cifs/fs01.corp.example.com
```

If that fails, Windows falls back to NTLM, or the sign-in fails. Common reasons:

- You use the **IP address** or an alias. Use the real name.
- The clocks differ by more than 5 minutes.
- The alias isn't registered. Add it on the server, so that the SPN and the settings are right:

```powershell
netdom computername fs01 /add:files.corp.example.com
setspn -Q cifs/files.corp.example.com
setspn -X          # looks for duplicates
```

Don't add SPNs by hand for the server's normal name. Windows covers `cifs/` with the existing `HOST/` entry.

## Slow

| Question | How |
|---|---|
| Which version and path? | `Get-SmbConnection`, `Get-SmbMultichannelConnection` |
| Network or disk? | Copy one large file, then look at the server's disks in Performance Monitor |
| Many small files? | Normal. `robocopy <source> <target> /E /MT:16` works on several at once |
| Virus scanner? | Look at its load on the server and the client |

Signing isn't the usual reason on current processors. Don't turn it off for speed.

## Logs

| Log | Contains |
|---|---|
| `Microsoft-Windows-SMBClient/Connectivity` | Failed connections |
| `Microsoft-Windows-SMBClient/Security` | Signing, guest access |
| `Microsoft-Windows-SMBServer/Security` | Refused sign-ins |
| `Microsoft-Windows-SMBServer/Operational` | Problems of the server |

---

## Verify resolution

- Test with the account of the user who had the problem, not as an administrator.
- Create, change and delete a test file.
- `Get-SmbConnection` shows version 3 and `Signed` or `Encrypted` as `True`.

## Sources

- [Microsoft: Control SMB signing](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-signing)
- [Microsoft: Slow SMB file transfer](https://learn.microsoft.com/en-us/windows-server/storage/file-server/troubleshoot/slow-file-transfer)

## See also

- [SMB — Known Issues](known-issues.md)
- [Share permissions](../permissions/index.md)
