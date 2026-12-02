---
tags:
  - security
  - vxrail
description: "VxRail security: vCenter SSO integration, VxRail Manager account lockout policy, TLS 1.2 enforcement, SCG certificate management, and role separation for..."
---
# VxRail Security

<div class="kb-summary">
VxRail security: vCenter SSO integration, VxRail Manager account lockout policy, TLS 1.2 enforcement, SCG certificate management, and role separation for VxRail Admin.

*Applies to: VxRail 7.x / 8.x*
</div>

---

```d2
direction: down

external: External / Untrusted {shape: rectangle}
hardening_checklist: "Hardening Checklist" {shape: rectangle}
idrac_hardening: "iDRAC Hardening" {shape: rectangle}
esxi_lockdown_mode: "ESXi Lockdown Mode" {shape: rectangle}
vsan_encryption: "vSAN Encryption" {shape: rectangle}
certificate_management: "Certificate Management" {shape: rectangle}
vcenter_rbac: "vCenter RBAC" {shape: rectangle}
core: "VxRail Core" {shape: hexagon}

external -> hardening_checklist: traffic in
hardening_checklist -> idrac_hardening
idrac_hardening -> esxi_lockdown_mode
esxi_lockdown_mode -> vsan_encryption
vsan_encryption -> certificate_management
certificate_management -> vcenter_rbac
vcenter_rbac -> core: secured path
```

## Before you begin

- **Access:** vCenter Administrator role
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Hardening Checklist

- [ ] All iDRAC default credentials changed; iDRAC access restricted to management VLAN
- [ ] iDRAC audit logging enabled on all nodes
- [ ] Secure Boot enabled on all nodes (where supported by node generation)
- [ ] ESXi lockdown mode enabled (Normal minimum; Strict for high-security environments)
- [ ] ESXi root password changed from default; stored in vault; local access via break-glass only
- [ ] vSAN data-at-rest encryption enabled for clusters handling sensitive data
- [ ] VxRail Manager and ESXi certificates replaced with CA-signed certs via VxRail Manager workflow
- [ ] vCenter RBAC scoped — VxRail operator role mapped to an AD group; no shared admin credentials
- [ ] SNMP community strings managed via vault; v3 preferred over v2c
- [ ] Syslog forwarding from ESXi hosts to SIEM configured

---

## iDRAC Hardening

Each VxRail node has a dedicated iDRAC management interface. Harden at deployment:

```bash
# From iDRAC RACADM CLI — set a strong password for the root account
racadm set iDRAC.Users.2.Password <new-password>

# Disable unused interfaces (serial, local RACADM if not required)
racadm set iDRAC.LocalSecurity.LocalConfig 0

# Enable iDRAC audit logging
racadm set iDRAC.AuditLog.Enable 1

# Restrict iDRAC to management network subnet (IP filter)
racadm set iDRAC.IPBlocking.BlockEnable 1
racadm set iDRAC.IPBlocking.RangeAddr <mgmt-subnet>
racadm set iDRAC.IPBlocking.RangeMask <subnet-mask>
```


```text title="Expected output"
RACADM: Performing set on property iDRAC.Users.2.Password
(no output — command completes silently)
RACADM: Performing set on property iDRAC.LocalSecurity.LocalConfig
(no output — command completes silently)
RACADM: Performing set on property iDRAC.AuditLog.Enable
(no output — command completes silently)
RACADM: Performing set on property iDRAC.IPBlocking.BlockEnable
(no output — command completes silently)
RACADM: Performing set on property iDRAC.IPBlocking.RangeAddr
(no output — command completes silently)
RACADM: Performing set on property iDRAC.IPBlocking.RangeMask
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `RACADM: Error: DRAC_E_INVALID_PARAMETER (DRAC error 0x00000002)` | Verify the password meets iDRAC complexity requirements (minimum 8 characters, uppercase, lowercase, number, special character) and that user ID 2 exists. |
    | `RACADM: Error: DRAC_E_UNSUPPORTED_OPERATION (DRAC error 0x00000005)` | Ensure you are connected to the iDRAC via SSH or serial console with root/DRAC credentials, not a remote RACADM session. |
    | `RACADM: Error: DRAC_E_INVALID_IPADDRESS (DRAC error 0x00000009)` | Verify the management subnet IP address and mask are in valid CIDR notation (e.g., 10.0.0.0 and 255.255.255.0). |
---

## ESXi Lockdown Mode

Lockdown mode forces all ESXi management through vCenter, preventing direct host access.

| Mode | Effect |
|---|---|
| Normal lockdown | Limits direct access. Only some users can use DCUI |
| Strict lockdown | Stops DCUI. Some approved accounts may still have direct access. **Losing vCenter could mean reinstalling the host** (see the [VxRail access page](access-control.md)) |

**Before changing lockdown mode:** follow the steps on the [VxRail access page](access-control.md).


!!! danger "Commands that changed access to hosts removed"
    The old command turned on lockdown mode on **every host in a cluster**. **No other way in was tested first.** **If a change may have started, keep every working vCenter, host and console session open. Don't repeat, undo or extend it.** Contact the VMware and security teams and vendor support. Say which hosts may be affected, and when it happened. Don't turn lockdown mode on or off, choose "Remediate", change maintenance mode, or restart or disconnect hosts on your own. From a **separate** session, test approved vCenter and emergency console access. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If someone may have got in without permission, let the security team lead.** The safety steps are general guidance, not a vendor procedure.

**We haven't confirmed which lockdown mode, accounts or direct host access VxRail needs.** Our local copy of Dell's API cookbook doesn't mention lockdown mode. Check Dell's guide for your exact version and ask Dell support before changing anything. **Don't add or remove Exception Users, even `root` or VxRail service accounts, until Dell, Broadcom and the security team agree.** Removing an account could stop VxRail updates or support tools from working.

```powershell
# View only: check one host. $conn must be your approved vCenter connection
Get-VMHost -Name "<vxrail-host>" -Server $conn -ErrorAction Stop |
    Select-Object Name, @{N="Lockdown";E={$_.ExtensionData.Config.LockdownMode}}
```

**A blank result or an error means the check failed.** A result only shows the current mode. It doesn't prove that emergency access works.


**Exception list** (accounts that can access even in lockdown mode):

```powershell
# View exception users
Get-VMHost "vxr-host" | Get-View | Select -ExpandProperty Config | Select -ExpandProperty LockdownExceptionUsers
```

---

## vSAN Encryption

For workload domains with sensitive data requirements:

1. Deploy and configure a KMS (Key Management Server) — the KMS must be HA-redundant.
2. In vCenter → Cluster → Configure → vSAN → Services → Data-at-Rest Encryption → Enable.
3. Accept the warning about re-formatting disk groups (initial enablement triggers a rolling disk group reformat — plan for resync time).
4. Configure key rotation schedule per policy.

**Verify encryption is active:**

```bash
# From ESXi on a VxRail node
esxcli vsan debug object list | grep -i "encrypt"

# PowerCLI
Get-Cluster | Get-View | Select -ExpandProperty ConfigurationEx | Select -ExpandProperty VsanConfigInfo
```


```text title="Expected output"
# esxcli vsan debug object list | grep -i "encrypt"
Object UUID: 52e4c8f1-a3b2-4d7e-9c1f-8e2b3a4c5d6e Flags: 0x0001 (encrypted) Policy: raid1 Size: 102400 MB
Object UUID: 7f3a9b2c-1d4e-5a6f-8b9c-2e3f4a5b6c7d Flags: 0x0001 (encrypted) Policy: raid5 Size: 204800 MB
Object UUID: 9c2d1e3f-4a5b-6c7d-8e9f-0a1b2c3d4e5f Flags: 0x0000 (unencrypted) Policy: raid1 Size: 51200 MB

# Get-Cluster | Get-View | Select -ExpandProperty ConfigurationEx | Select -ExpandProperty VsanConfigInfo
Enabled                    : True
EncryptionEnabled          : True
EncryptionKeyProvider      : kmip
EncryptionKeyProviderId    : kmip-provider-01
EncryptionKeyStatus        : connected
EncryptionCipherAlgorithm  : AES-256
EncryptionDeduplication    : True
EncryptionCompressionLevel : 6
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Connect-VIServer : The server certificate could not be validated` | Add `-IgnoreCertificateErrors` to the PowerCLI command or configure trusted certificates on the vCenter server. |
    | `esxcli: Unknown command or namespace vsan debug object` | Verify VSAN is licensed and enabled on the ESXi host by running `esxcli vsan cluster get`. |
---

## Certificate Management

VxRail Manager orchestrates certificate replacement for both ESXi hosts and VxRail Manager itself.

```text
VxRail Manager UI → System → Certificates → Replace Certificate
```

**ESXi host certificate renewal:**

- This is done via VxRail Manager, not directly through vCenter.
- VxRail Manager will push the certificate to all nodes in the cluster.
- Schedule during a low-risk window — the certificate replacement causes a brief disruption to the vCenter-host connection.

**VxRail Manager certificate renewal:**

1. Generate a CSR from VxRail Manager → System → Certificates → Generate CSR.
2. Submit to internal CA and receive the signed cert.
3. Import via VxRail Manager → System → Certificates → Upload Certificate.

---

## vCenter RBAC

VxRail does not require vCenter Admin on the cluster for routine operations — scope access appropriately.

| Role | Scope | Purpose |
|---|---|---|
| VxRail Administrator | VxRail cluster object | Full VxRail Manager and LCM operations |
| vCenter Administrator | Management domain vCenter | Break-glass only |
| Read-Only | VxRail cluster | Monitoring-only access |

Map these roles to AD groups — avoid assigning roles to individual AD user accounts.

---

## Syslog Forwarding


!!! danger "Command that changed every host in a cluster removed"
    The old command replaced each host's log target with **one UDP server**, then restarted logging on **every host in a cluster**. It didn't save the old targets or check that logs arrived. Its check also listed **every host PowerCLI found**, not just this cluster. **If a change may have started, contact the logging and security teams straight away.** Check that recent test events from **every affected host** reach each approved log server. Don't delete local logs, restart logging again or send another list of servers. **If logs may have been lost or gone to the wrong place, or an attack may be involved, let the security team lead.** Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. The safety steps are general guidance, not a vendor procedure.

**To change where hosts send their logs:**

1. Save each host's current log targets in approved storage. **A new value may replace every existing target**, including security log servers.
2. Get the complete approved list from the logging and security teams, including the protocol and port. Check that the firewall allows it. Ask whether UDP is acceptable, because it can drop logs without warning.
3. Get approval. Change **one host**, using vCenter or Broadcom's guide for your version.
4. Send a test event, and check that it reaches **every** approved log server. Check that security alerts still work.
5. If anything fails or isn't clear, stop and get help. Change the next host only after the last one has passed.

**For VxRail, also ask Dell support** whether VxRail Manager or its updates depend on these settings.
