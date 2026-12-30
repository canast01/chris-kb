---
tags:
  - security
  - vcenter
  - vmware
  - vsphere-8
description: "Authentication reference covering SSO Security, TLS Configuration, Certificates to Track, Certificate Replacement Process, Validation After Replacement..."
---
# vCenter Security — Authentication

<div class="kb-summary">
Authentication reference covering SSO Security, TLS Configuration, Certificates to Track, Certificate Replacement Process, Validation After Replacement and 5 more sections.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>
![vCenter Security — Authentication](../../../../../assets/virtualization-vmware-vcenter-security-authentication.svg)

## Before you begin

- **Access:** vCenter Administrator role
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## SSO Login Flow

```plantuml
@startuml
skinparam sequenceMessageAlign center

participant "Admin Browser" as Browser
participant "vSphere Client" as Client
participant "SSO / STS" as SSO
participant "Identity Source\n(AD / LDAP)" as AD
participant "vCenter Server" as VC

Browser -> Client: HTTPS login request
Client -> SSO: Redirect to SSO login page
Browser -> SSO: Submit credentials (user@domain)
SSO -> AD: LDAP bind — validate credentials
AD --> SSO: Bind success + group membership
SSO --> Browser: Signed SAML token
Browser -> Client: Submit SAML token
Client -> VC: Validate token with SSO
VC --> Client: Session established
Client --> Browser: vSphere inventory
@enduml
```

## TLS Configuration

vCenter enforces TLS 1.2 minimum by default (vSphere 7.0+). TLS 1.0 and 1.1 are disabled.

### Certificate Modes

| Mode | Description | When to Use |
|---|---|---|
| VMCA (default) | vCenter acts as CA; signs all vCenter/host certs | Lab, small deployments |
| Custom CA | Enterprise CA signs all certs; VMCA subordinate to enterprise CA | Enterprise/compliance |
| Hybrid | VMCA for machine SSL; custom CA for solution user certs | Transitional |
| External CA — all custom | All certs replaced with enterprise CA-signed certs | Strict compliance |

### Certificate Replacement — Machine SSL (VCSA)

```bash
# On VCSA shell
/usr/lib/vmware-vmca/bin/certificate-manager
# Option 1: Generate CSR signed by external CA
# Option 5: Replace machine SSL certificate
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to connect to VMware Certificate Authority. Please check VMCA service status.` | Verify the VMware Certificate Service is running with `service-control --status vmcad` (KB 344633) and start it if needed. |

Replacement requires vCenter services restart. Plan a maintenance window.

### Certificate Monitoring

```powershell
# PowerCLI — check vCenter endpoint certificate expiry
$req = [Net.HttpWebRequest]::Create("https://<vcenter>")
$req.GetResponse() | Out-Null
$cert = $req.ServicePoint.Certificate
[DateTime]::Parse($cert.GetExpirationDateString())
```

```bash
# Check certificate expiry from outside VCSA
echo | openssl s_client -connect <vcenter-fqdn>:443 -servername <vcenter-fqdn> 2>/dev/null \
  | openssl x509 -noout -dates

# List certificates in VECS store on VCSA (SSH)
/usr/lib/vmware-vmafd/bin/vecs-cli entry list --store MACHINE_SSL_CERT --text \
  | grep -E "Alias|Not After"
```

## Certificates to Track

| Certificate | Location | Risk if Expired |
|---|---|---|
| vCenter Machine SSL | VAMI → Certificate Management | Browser warnings, API failures |
| VMCA Root Certificate | VAMI → Certificate Management | Breaks all VMCA-issued certs |
| STS Certificate | vSphere Client → SSO → Certificates | Login failures platform-wide |
| Solution User Certificates | VAMI → Certificate Management | Service-to-service auth failures |

## Certificate Replacement Process

```d2
direction: right

id1: "Identify expiring cert\n(VAMI / openssl check" {shape: rectangle}
id2: "Confirm vCenter\nbackup is current" {shape: rectangle}
id3: "Schedule maintenance\nwindow" {shape: rectangle}
id4: "Replace via\ncertificate-manager" {shape: rectangle}
id5: "Restart affected\nservices" {shape: rectangle}
id6: "Validate browser,\nSSO, integrations" {shape: rectangle}

id1 -> id2
id2 -> id3
id3 -> id4
id4 -> id5
id5 -> id6
```

1. Identify the certificate and replacement method (VMCA, custom CA, or self-signed)
2. Confirm backup of vCenter is current
3. Schedule a maintenance window
4. Replace the certificate using the appropriate method
5. Restart affected services
6. Validate all integrations and logins

## Validation After Replacement

- Browser access to vCenter confirmed with no certificate warning
- All ESXi hosts Connected
- SSO login working for both local and AD accounts
- Aria, NSX, and backup integrations confirmed working

## Emergency Escalation

If certificate expiry causes a login or service failure:
- Check if the local administrator account (`administrator@vsphere.local`) still works
- Engage VMware support if SSO or STS cannot be recovered in place

---

## Identity Provider Federation

vCenter can send users to an outside identity provider to sign in. vCenter then never sees the password, and the provider can require MFA. It uses **OpenID Connect**, not SAML.

| Provider | Needs |
|---|---|
| AD FS | vSphere 7.0 or later |
| Okta | vSphere 8.0 Update 1 or later |
| Microsoft Entra ID | vSphere 8.0 Update 2 or later |
| PingFederate | vSphere 8.0 Update 3 or later |

- **Only one** outside provider at a time, plus the local `vsphere.local` domain
- **AD FS** needs an Application Group with OpenID Connect, not a Relying Party Trust for SAML
- **Okta, Entra ID and PingFederate** also need a SCIM application, which copies users and groups to vCenter
- **VMware Cloud Foundation 9.0** single sign-on is a separate feature. It accepts SAML 2.0 as well

Follow [Broadcom's guide for your provider](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-authentication/vsphere-authentication-with-vcenter-single-sign-on-authentication/configuring-vcenter-server-identity-provider-federation-authentication.html). Before you switch, read [MFA for vCenter](../../../../../security/mfa/operations/index.md#mfa-for-vcenter).

After that, give permissions to groups, not to single users.

---

## vCenter Enhanced Linked Mode (ELM)

Enhanced Linked Mode connects multiple vCenter instances to a shared SSO domain, providing single-pane-of-glass management across sites.

| Feature | Linked Mode |
|---|---|
| Single login | Yes — authenticate once, manage all vCenters |
| Shared roles | Yes — roles defined on one vCenter are visible on others |
| Shared permissions | Partially — global permissions apply to all; local permissions are per-vCenter |
| Shared inventory | Yes — view VMs and hosts across all vCenters |
| vMotion across vCenters | Yes — cross-vCenter vMotion supported (requires same SSO domain) |

```powershell
# Connect to multiple vCenters simultaneously
Connect-VIServer -Server vcenter-lon.example.local, vcenter-ams.example.local

# List all VMs across both vCenters
Get-VM | Select-Object Name, @{N="vCenter";E={$_.Uid.Split(':')[0]}}, PowerState

# Disconnect all
Disconnect-VIServer * -Confirm:$false
```

---

## Unlocking Accounts

### Unlock administrator@vsphere.local

```bash
# KB 326186: unlock from the vSphere Client as another SSO administrator
#   Administration > Single Sign-On > Users and Groups > Users > select account > More > Unlock
# If no other SSO administrator exists or the password is forgotten, reset it from the VCSA Bash shell:
shell.set --enabled true    # in the appliance shell, then type: shell
/usr/lib/vmware-vmdir/bin/vdcadmintool
# Select option 3 (Reset account password); Account UPN: administrator@vsphere.local
# Log in with the generated temporary password and change it
```


```text title="Expected output"
Output varies by environment and build; see https://knowledge.broadcom.com/external/article/326186/resetting-forgotten-or-locked-vcenter-se.html (vdcadmintool shows a menu; option 3 prints a temporary password). In Enhanced Linked Mode the new password replicates to all linked vCenters.
```

### Unlock an AD Account (from vCenter)

AD account lockouts caused by vCenter (e.g. cached wrong password in identity source):
1. Check if the bind account password has changed — update in **SSO → Identity Sources → Edit**
2. Unlock the AD account from Active Directory Users and Computers or PowerShell:
   ```powershell
   # On a domain controller
   Unlock-ADAccount -Identity jsmith
   ```
3. If authentication state still looks stale, restart the Security Token Service (stop, then start — KB 344633):
   ```bash
   service-control --stop vmware-stsd && service-control --start vmware-stsd
   ```

   ```text title="Expected output"
   Output varies by environment and build; see https://knowledge.broadcom.com/external/article/344633/stopping-starting-or-restarting-vmware-v.html
   ```

---

## Related Reference

- [Standard LDAP Integration](../../../../../security/ldap-integration/index.md) — field reference, service account standards, TLS requirements, and connectivity testing
- [MFA for vCenter](../../../../../security/mfa/operations/index.md#mfa-for-vcenter) — which providers work, and what to check before you switch

## See also

- [vCenter Security — Access Control](../access-control/)
- [vCenter Security — Hardening](../hardening/)
