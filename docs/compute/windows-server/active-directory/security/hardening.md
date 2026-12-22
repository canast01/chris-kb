---
tags:
  - security
  - windows
description: "Hardening reference covering AD Hardening Controls Flow, DCSync Attack Detection, Defender for Identity Deployment, Hardening Checklist."
---
# Active Directory — Hardening

<div class="kb-summary">
Hardening reference covering AD Hardening Controls Flow, DCSync Attack Detection, Defender for Identity Deployment, Hardening Checklist.

*Applies to: Windows Server 2019 / 2022*
</div>
![Active Directory — Hardening](../../../../assets/compute-windows-server-active-directory-security-hardening.svg)

## Before you begin

- **Access:** Local Administrator or Domain Admin on target hosts
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## AD Hardening Controls Flow

```d2
direction: right

a: "Protect AD" {shape: rectangle}
p: "Protected Users group\nno NTLM, RC4 or delegation" {shape: rectangle}
l: "Require LDAP signing\nand channel binding" {shape: rectangle}
k: "Kerberos with AES\nTurn off RC4 after testing" {shape: rectangle}
w: "Admin workstations\nfor Tier 0" {shape: rectangle}
m: "Defender for Identity\nsensor on every DC" {shape: rectangle}
x: "Alerts on DCSync,\npass-the-hash and\nlateral movement" {shape: rectangle}

a -> p
a -> l
a -> k
a -> w
a -> m
m -> x
```

## DCSync Attack Detection

```powershell
# Defender for Identity alert: "Directory Services Replication Request"
# Also: Event ID 4662 with access mask 0x100 (Replicating Directory Changes)
Get-WinEvent -ComputerName dc1 -FilterHashtable @{
    LogName='Security'; Id=4662
} -MaxEvents 200 | Where-Object { $_.Message -match "1131f6aa" -or $_.Message -match "1131f6ad" }
# These GUIDs = Replicating Directory Changes (All)
```

## Defender for Identity Deployment

```powershell
# Install MDI sensor on each DC
# Download sensor installer from MDI portal → Sensors → + Sensor
# On DC:
.\Azure ATP Sensor Setup.exe /quiet NetFrameworkCommandLineArguments="/q" AccessKey="<sensor-key>"

# Verify sensor status
# MDI portal → Sensors → confirm all DCs show "Running"
```

## Hardening Checklist

- [ ] **Don't add all Tier 0 accounts to Protected Users at once.** Microsoft says this could lock them all out. Follow the [safe steps](../authentication/#protected-users-group), and keep a tested emergency account out of the group
- [ ] LDAP signing = Require on all DCs
- [ ] LDAP channel binding = Always on all DCs
- [ ] Kerberos RC4 disabled via GPO
- [ ] AdminSDHolder ACL reviewed for unexpected permissions
- [ ] Defender for Identity sensor on all DCs, alerting active
- [ ] Privileged accounts have no email, no SPN, no internet
- [ ] PAW policy applied and enforced
- [ ] Fine-grained password policy applied to admin groups (min 20-char passphrase)
- [ ] AD Recycle Bin enabled (forest functional level 2008 R2+)
- [ ] Audit policy: Account logon, Directory Service Access, Account Management all enabled

---

## See also

- [Active Directory — Authentication](../authentication/)
- [Active Directory — Access Control](../access-control/)
- [Active Directory — Encryption](../encryption/)
