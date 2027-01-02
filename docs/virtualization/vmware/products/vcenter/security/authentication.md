---
tags:
  - security
  - vcenter
  - vmware
  - vsphere-8
description: "Sign-in to vCenter and its certificates: how it works, which certificates to watch, and how to replace them."
---
# vCenter Security — Authentication

<div class="kb-summary">
Sign-in to vCenter and its certificates: how it works, which certificates to watch, and how to replace them.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

## Before you begin

- **Access:** the *Administrator* role, at the level that you change
- **Way back:** save the current settings first, and keep a second way to sign in. Security settings can lock you out
- **Test:** try it on one test system first, and get approval for the real one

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

## TLS and Certificates

vCenter 8.0 and later only accept TLS 1.2 and newer.

To check, renew or replace certificates, see [Certificates and Encryption](encryption.md). If the STS certificate ends, **nobody can log in**, so check its date every month.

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

Up to 15 vCenters share one sign-in domain. You sign in once, and see them all.

!!! warning "On the way out"
    In version 9.0, Linked Mode still works, but it's [deprecated](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/release-notes/vmware-cloud-foundation-90-release-notes/platform-product-support-notes.html). Don't start with it now.

| | Linked Mode | vCenter linking in VCF Operations |
|---|---|---|
| vCenter | the same version on all | 9.0 or later, versions may differ |
| See all in one window | yes | yes |
| Roles, tags and global permissions | copied to all | **not** copied. Set them on each one |
| Permissions on folders and machines | per vCenter | per vCenter |
| Most vCenters in a group | 15 | 15 |

- **You can't use both.** Leave Linked Mode first, and also before you use [VCF Single Sign-On](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/fleet-management/what-is/points-to-consider-while-setting-up-vmware-cloud-foundation-sso.html)
- **Before any change,** back up all linked vCenters, or make snapshots while **all** of them are switched off. One old snapshot can damage the whole group
- **Moving machines between vCenters** doesn't need Linked Mode. Since 7.0 U1c, the sign-in domains may differ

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

Official help: [Broadcom KB 326186](https://knowledge.broadcom.com/external/article/326186/resetting-forgotten-or-locked-vcenter-se.html). Vdcadmintool shows a menu; option 3 prints a temporary password. In Enhanced Linked Mode the new password replicates to all linked vCenters.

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

   Official help: [Broadcom KB 344633](https://knowledge.broadcom.com/external/article/344633/stopping-starting-or-restarting-vmware-v.html).

---

## Related Reference

- [Standard LDAP Integration](../../../../../security/ldap-integration/index.md) — field reference, service account standards, TLS requirements, and connectivity testing
- [MFA for vCenter](../../../../../security/mfa/operations/index.md#mfa-for-vcenter) — which providers work, and what to check before you switch

## See also

- [vCenter Security — Access Control](../access-control/)
- [vCenter Security — Hardening](../hardening/)
