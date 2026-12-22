---
tags:
  - troubleshooting
  - smb
  - networking
  - known-issues
description: "Common SMB problems with cause and solution: old devices after a Windows upgrade, password prompts, locked files, Linux mounts and slow copies."
---
# SMB — Known Issues

<div class="kb-summary">
Common SMB problems, each with its cause and solution. For an unknown cause, start with [SMB Troubleshooting](index.md).

*Applies to: Windows Server 2019 to 2025 · Windows 10 and 11 · Linux clients*
</div>

```d2
direction: right

w: "Since when?"
u: "Windows upgrade"
p: "Password change"
m: "Server or name\nchanged"
a: "Always"
u1: "Signing, guest access,\nversion 1"
p1: "Stored password"
m1: "DNS, SPN"
a1: "Rights, firewall"

w -> u -> u1
w -> p -> p1
w -> m -> m1
w -> a -> a1
```

## Before you begin

- Note the error number and the full path.
- Don't turn on version 1, and don't turn off signing, to get rid of an error.

---

## Connection

| Problem | Cause | Solution |
|---|---|---|
| Old storage device isn't reachable since Windows 11 24H2 | No signing, or guest access | Turn on signing and use an account there |
| Scanner can't save any more | It only knows version 1 | Update it, or let it send by e-mail or SFTP |
| Works by IP address, not by name | DNS, or a wrong SPN | Correct DNS, then `setspn -X` |
| Works at the office, not through the VPN | 445 is blocked, or packets are too large | Open 445 in the VPN, check the MTU |
| Mapped drive has a red cross after start | The network wasn't ready | Opens on click. Policy: "Always wait for the network" |

---

## Sign-in

| Problem | Cause | Solution |
|---|---|---|
| Asks for the password again and again | Old password is stored | `cmdkey /list`, then `cmdkey /delete:<target>` |
| Error 1219 | Another connection to the same server as a different user | `net use \\fs01\share /delete` for that one |
| Account gets locked | A service or a mapped drive with the old password | Event 4740 names the computer |

---

## Files and rights

| Problem | Cause | Solution |
|---|---|---|
| New group doesn't work | The ticket is older | Sign out and in again |
| User sees the folder, but can't open it | The share allows it, NTFS doesn't | Turn on [access-based view](../shares/index.md#useful-settings), or grant rights |
| File is locked, but nobody has it open | A connection that was cut | Wait some minutes, then [close that file](../sessions/index.md#a-file-is-locked) |
| Moved files have the wrong rights | Move on the same drive | [Check the rights](../ntfs/index.md#moved-files-keep-their-old-rights) |

---

## Linux

| Problem | Cause | Solution |
|---|---|---|
| `mount error(13)` | Wrong password, domain or rights | Check the credentials file. `sudo dmesg` has the exact reason |
| `mount error(112): Host is down` | No common version, often a server with version 1 only | Update the server |
| All files belong to root | No `uid=` and `gid=` | Add them to the mount options |

## See also

- [SMB Troubleshooting](index.md)
- [Sessions](../sessions/index.md)
