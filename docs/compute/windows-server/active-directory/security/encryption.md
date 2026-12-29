---
tags:
  - windows
  - security
description: "Active Directory encryption: the 2026 Kerberos RC4 change, LDAP signing, channel binding, LDAPS certificates and SMB signing."
---
# Active Directory — Encryption

<div class="kb-summary">
Move Kerberos off RC4, and require signed LDAP, without breaking old applications.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
a: "Read the events on every DC"
b: "Fix each old client"
c: "Wait, and read the events again"
q: "Is the list empty?" {shape: diamond}
d: "Require it"
a -> b
b -> c
c -> q
q -> b: "No"
q -> d: "Yes"
```

DC means domain controller.

!!! note "What was checked"
    The facts come from [Microsoft's Active Directory documentation](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview). Nothing here was run on a production domain.

## Before you begin

- **Access:** Domain Admin
- **Changes:** each of these settings can stop old clients. Read the events first, and change one thing at a time
- **Names:** replace anything in `<angle brackets>` with your own value

## Kerberos and RC4

RC4 is an old, weak kind of encryption. Microsoft turned it off by default on DCs during 2026, because of [CVE-2026-20833](https://support.microsoft.com/help/5073381):

| Update | What it did |
|---|---|
| January 2026 | Warnings only |
| April 2026 | AES only by default. You could still go back |
| July 2026 | AES only by default. **You can't go back** |

An account that needs RC4, and has no setting of its own, now fails. The usual error is `The encryption type requested is not supported by the KDC`.

**Find what still uses it.** Look at the ticket type in events 4768 and 4769. `0x17` means RC4:

```powershell
Get-WinEvent -ComputerName <dc> -FilterHashtable @{
  LogName = 'Security'; Id = 4769; StartTime = (Get-Date).AddHours(-4)
} | ForEach-Object {
  $d = @{}; ([xml]$_.ToXml()).Event.EventData.Data | ForEach-Object { $d[$_.Name] = $_.'#text' }
  if ($d.TicketEncryptionType -eq '0x17') {
    [pscustomobject]@{ Service = $d.ServiceName; User = $d.TargetUserName; From = $d.IpAddress }
  }
} | Sort-Object Service, User -Unique
```

Run it on every DC. It can be slow on a busy one.

**Fix it in this order:**

1. Change the service account's password. Very old accounts have no AES keys until you do
2. For a Linux or storage system, make a new keytab with AES
3. Update or replace the device
4. If nothing else works, allow RC4 **for that one account only**, and write down when you'll remove it:

    ```powershell
    Set-ADUser "<service_account>" -Replace @{'msDS-SupportedEncryptionTypes' = 0x1C}
    ```

    `0x1C` means RC4 and AES. For a computer account, use `Set-ADComputer`.

Test with `klist get <service>/<server>`. See [Microsoft's guide](https://learn.microsoft.com/en-us/windows-server/security/kerberos/detect-remediate-rc4-kerberos).

## LDAP Signing

Signing stops someone from changing LDAP traffic on its way. New Windows Server 2025 domains **require it by default**. Older or upgraded ones may not.

1. Look for event **2887** in the **Directory Service** log. It counts unsigned logins once a day
2. To see who they are, turn on more detail on each DC:

    ```cmd
    reg add HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Diagnostics /v "16 LDAP Interface Events" /t REG_DWORD /d 2 /f
    ```

3. Read event **2889**. It shows the IP address and account
4. Turn the detail off again by setting the value to `0`
5. Fix each app: use LDAPS, or turn on signing
6. When 2887 stops, open the **Default Domain Controllers Policy** and set **Domain controller: LDAP server signing requirements** to **Require signing**

After that, event **2888** counts what was refused.

## LDAP Channel Binding

This protects LDAPS from someone in the middle. The policy is **Domain controller: LDAP server channel binding token requirements**.

1. Set **When supported**, and watch for events **3039**, **3074** and **3075**
2. Fix or update those clients
3. Then set **Always**

## LDAPS Certificates

A DC needs a certificate with:

- its full name in the subject or the alternative names
- **Server Authentication** as a purpose
- a private key, in the computer's **Personal** store
- a CA that the clients trust

With an enterprise CA, use the **Kerberos Authentication** template and automatic enrollment. Test from another computer:

1. Start `ldp.exe`
2. Choose **Connection > Connect**, enter the DC's full name and port `636`, and tick **SSL**

The certificate protects the whole connection, so watch its end date.

## SMB Signing

DCs already ask for signed SMB, which protects Group Policy files. **Don't turn it off** for an old device. Check it:

```powershell
Get-SmbServerConfiguration | Select-Object RequireSecuritySignature, EnableSMB1Protocol
```

You want `True` and `False`.

## Encrypt the Disks and Backups

The AD database holds every password hash. Use BitLocker on DCs, above all in small offices, and encrypt their backups. For virtual DCs, limit who can copy the disks.

## Verify

- The RC4 script finds nothing, or only the exceptions you wrote down
- Event 2887 no longer appears
- Your most important apps can still log in

## See also

- [Active Directory — Authentication](authentication.md)
- [Active Directory — Hardening](hardening.md)
- [LDAP signing (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/ldap-signing)
