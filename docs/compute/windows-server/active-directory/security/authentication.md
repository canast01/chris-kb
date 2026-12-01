---
tags:
  - security
  - windows
description: "Authentication reference covering Privileged Access and Kerberos Security Flow, Privileged Access Workstations (PAWs), Protected Users Group, Kerberos..."
---
# Active Directory — Authentication

<div class="kb-summary">
Authentication reference covering Privileged Access and Kerberos Security Flow, Privileged Access Workstations (PAWs), Protected Users Group, Kerberos Encryption Policy, Related Reference.

*Applies to: Windows Server 2019 / 2022*
</div>
![Active Directory — Authentication](../../../../assets/compute-windows-server-active-directory-security-authenticat.svg)

## Before you begin

- **Access:** Local Administrator or Domain Admin on target hosts
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Privileged Access and Kerberos Security Flow

!!! warning "Diagram removed: don't use old copies"
    The diagram that was here had lost some of its labels or arrows, so it could be misleading. **Don't use saved or printed copies of it to plan or make changes.** Check the vendor's guide for your exact version instead.

## Privileged Access Workstations (PAWs)

PAWs are hardened, dedicated hosts:
- No internet browsing, email, or productivity apps
- AppLocker / WDAC policy allows only admin tools
- BitLocker + TPM + Secure Boot enforced
- Joined to separate PAW OU with restricted GPO

```powershell
# Verify PAW OU GPO — confirm internet-facing apps are blocked
Get-GPInheritance -Target "OU=PAW,OU=Tier0,DC=corp,DC=local"

# Check logon restriction policy on DC
Get-GPOReport -Name "Tier0-Logon-Restrictions" -ReportType Html -Path C:\Reports\tier0-gpo.html
```

## Protected Users Group


!!! danger "Command that added two administrators at once removed"
    The old block added two Tier 0 administrators to `Protected Users` together. Microsoft says **never to add all highly privileged accounts until you've thoroughly tested the impact**. If you do, **every one of them could be locked out**. The restrictions can't be worked around, and they also apply to administrators. **Never add service or computer accounts.**

    1. Keep a tested emergency administrator account **out** of the group. Make sure it can sign in.
    2. Check that each account can use Kerberos with AES. An account may need a password change first, so plan that with the Active Directory team.
    3. Test apps, remote access and admin tools with **one approved test account** that isn't highly privileged. Keep another administrator signed in, and have a tested way to recover.
    4. Get approval before you add each highly privileged account. Add **one at a time**, and check that it can sign in before you add the next.

    If someone used the old command or checklist, have the Active Directory and security teams check who is in the group. They should also make sure administrators can sign in. **Don't remove anyone until they've checked.** **Source:** Microsoft's *Protected Users security group* and *Guidance about how to configure protected accounts*. The advice on approval, emergency accounts and recovery is general safety guidance.

```powershell
# Show current members (this only shows information)
Get-ADGroupMember -Identity "Protected Users" -ErrorAction Stop |
    Select-Object SamAccountName, DistinguishedName
```


Protected Users group members cannot:
- Authenticate with NTLM, DES, or RC4
- Use unconstrained delegation
- Have their credentials cached on non-DCs

## Kerberos Encryption Policy

```powershell
# Verify Kerberos encryption GPO is applied to DCs
# GPO setting: Computer → Windows Settings → Security Settings →
# Local Policies → Security Options → "Network security: Configure encryption types allowed for Kerberos"
# Desired: AES128_HMAC_SHA1, AES256_HMAC_SHA1 only (DES and RC4 unchecked)

# Check if RC4 is still in use (legacy clients will fail after disabling)
# Event ID 4769 with "Ticket Encryption Type: 0x17" = RC4 in use
Get-WinEvent -ComputerName dc1 -FilterHashtable @{
    LogName='Security'; Id=4769
} -MaxEvents 500 | Where-Object { $_.Message -match "0x17" } | Select-Object -First 10 TimeCreated, Message
```
---

## Related Reference


---

## See also

- [Active Directory — Access Control](../access-control/)
- [Active Directory — Hardening](../hardening/)
- [Active Directory — Encryption](../encryption/)
