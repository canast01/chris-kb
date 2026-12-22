---
tags:
  - powershell
  - security
description: "PowerShell encryption: ConvertTo-SecureString, New-SelfSignedCertificate, encrypting credential exports, and SecretManagement module for vault integration."
---
# PowerShell — Encryption

<div class="kb-summary">
PowerShell encryption: `ConvertTo-SecureString`, `New-SelfSignedCertificate`, encrypting credential exports, and SecretManagement module for vault integration.

*Applies to: PowerShell 7.6 (LTS) and 7.7*
</div>

---

```d2
direction: down

powershell_encryption_and_secure_com: "PowerShell Encryption and Secure Communication" {shape: rectangle}
encryption_reference: "Encryption Reference" {shape: rectangle}

powershell_encryption_and_secure_com -> encryption_reference: hardens
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## PowerShell Encryption and Secure Communication

```d2
direction: down

p: "Password typed at a prompt\nGet-Credential" {shape: rectangle}
c: "PSCredential\nholds a SecureString" {shape: rectangle}
x: "Export-Clixml\nencrypted on Windows only" {shape: rectangle}
i: "Import-Clixml\nsame user, same computer" {shape: rectangle}
s: "New-PSSession -UseSSL\nWinRM HTTPS, port 5986" {shape: rectangle}
r: "Remote computer" {shape: rectangle}

p -> c
c -> x: "save"
x -> i: "load"
i -> c
c -> s: "use"
s -> r
```

## Encryption Reference

| Technique | Scope | Use case |
|---|---|---|
| `SecureString` | In-memory | Pass passwords to cmdlets |
| DPAPI / `ConvertFrom-SecureString` | Current user + machine | Store encrypted values on disk |
| `Export-Clixml` | Current user + machine | Serialize full `PSCredential` objects |
| WinRM over HTTPS (port 5986) | In-transit | Secure remote sessions |
| Azure Key Vault + SecretManagement | Cross-machine | Enterprise secret storage |

---

## See also

- [PowerShell — Hardening](../hardening/)
- [PowerShell — Authentication](../authentication/)
- [PowerShell — Access Control](../access-control/)
