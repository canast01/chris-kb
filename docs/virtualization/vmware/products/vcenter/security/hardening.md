---
tags:
  - security
  - vcenter
  - vmware
  - vsphere-8
description: "Hardening reference covering TLS Configuration, SSO Password and Lockout Policy, ESXi Host Lockdown Mode, Firewall Hardening, Audit Logging Configuration..."
---
# vCenter Security — Hardening

<div class="kb-summary">
Hardening reference covering TLS Configuration, SSO Password and Lockout Policy, ESXi Host Lockdown Mode, Firewall Hardening, Audit Logging Configuration and 3 more sections.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>
![vCenter Security — Hardening](../../../../../assets/virtualization-vmware-vcenter-security-hardening.svg)

---

## Before you begin

- **Access:** vCenter Administrator role
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## TLS Configuration

vCenter 7.0+ enforces TLS 1.2 minimum. Verify after upgrading from older vSphere versions:

```bash
# TLS Reconfiguration Utility (KB 313841) — not bundled with vCenter; download and install it first.
# vCenter 7.0 / 8.0 install path:
cd /usr/lib/vmware-TlsReconfigurator/VcTlsReconfigurator

# Back up the current configuration, then allow TLS 1.2 only
./reconfigureVc backup
./reconfigureVc update -p TLSv1.2
```


```text title="Expected output"
Output varies by environment and build; see https://knowledge.broadcom.com/external/article/313841/managing-tls-protocol-configuration-for.html (order of operations: vSphere Update Manager, vCenter Server, ESXi hosts; destroy/disable vCenter HA before running the utility).
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `cd: /usr/lib/vmware-TlsReconfigurator/VcTlsReconfigurator: No such file or directory` | The utility is not shipped with vCenter — download and install it as described in KB 313841. |
    | `ERROR: Failed to update TLS version: Service dependency error` | Stop and start all services with `service-control --stop --all && service-control --start --all` (KB 344633) before retrying. |
    | `ERROR: Certificate validation failed during reconfiguration` | Regenerate the vCenter certificate using the Certificate Manager tool before applying TLS changes. |
Test TLS from outside the appliance:
```bash
# Verify only TLS 1.2+ is accepted
openssl s_client -connect vcenter.example.local:443 -tls1   # should fail
openssl s_client -connect vcenter.example.local:443 -tls1_1 # should fail
openssl s_client -connect vcenter.example.local:443 -tls1_2 # should succeed
```


```text title="Expected output"
# First command (TLS 1.0) — should fail
CONNECTED(00000003)
139911234567890:error:1409442E:SSL routines:ssl3_read_bytes:tlsv1 alert protocol version:../ssl/record/rec_read_c.c:583:SSL alert number 70
---

# Second command (TLS 1.1) — should fail
CONNECTED(00000003)
139911234567890:error:14094410:SSL routines:ssl3_read_bytes:sslv3 alert handshake failure:../ssl/record/rec_read_c.c:583:SSL alert number 40
---

# Third command (TLS 1.2) — should succeed
CONNECTED(00000003)
depth=0 CN = vcenter.example.local, O = VMware, C = US
verify error:num=18:self signed certificate
verify return:1
depth=0 CN = vcenter.example.local, O = VMware, C = US
verify return:1
---
Certificate chain
 0 s:CN = vcenter.example.local, O = VMware, C = US
   i:CN = vcenter.example.local, O = VMware, C = US
subject=CN = vcenter.example.local, O = VMware, C = US
issuer=CN = vcenter.example.local, O = VMware, C = US
---
Cipher   : ECDHE-RSA-AES256-GCM-SHA384
Protocol : TLSv1.2
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `connect: Connection refused` | Verify vCenter is running and listening on port 443 with `netstat -tlnp | grep 443`. |
    | `error:1409442E:SSL routines:ssl3_read_bytes:tlsv1 alert protocol version` | This is expected output indicating TLS 1.0 is correctly rejected; no action needed. |
    | `error:14094410:SSL routines:ssl3_read_bytes:sslv3 alert handshake failure` | This is expected output indicating TLS 1.1 is correctly rejected; no action needed. |
---

## SSO Password and Lockout Policy

Configure at **Administration → Single Sign On → Configuration → Policies → Password Policy**:

| Parameter | Recommended Value | Notes |
|---|---|---|
| Maximum lifetime | 90 days | Apply to vsphere.local accounts; AD accounts follow AD policy |
| Minimum length | 16 characters | Longer is better; 20 characters for break-glass accounts |
| Complexity | Uppercase + lowercase + digits + special | All four categories required |
| Lockout (failed attempts) | 5 attempts | Prevents brute-force |
| Lockout duration | 5 minutes | Auto-unlock; increase to 30 minutes for admin accounts |
| Failed attempt interval | 3 minutes | Window in which failures are counted |

Lockout policy (separate from password policy): **Administration → SSO → Configuration → Lockout Policy**:
- Maximum number of failed login attempts: 5
- Time interval between failures: 3 minutes
- Unlock time: 5 minutes (0 = never auto-unlock; requires manual unlock)

---

## ESXi Host Lockdown Mode

Lockdown mode limits direct access to ESXi hosts. **Read the limits and safety steps below before changing it.** In vCenter, find it at **vCenter → Host → Configure → System → Security Profile → Edit → Lockdown Mode**.

```d2
direction: down

start: "Do you need to change\nlockdown mode on this host?" {shape: diamond}
leave: "Leave it as it is" {shape: rectangle}
ready: "Has the one-host plan been approved?\nHave vCenter and emergency access\nboth been tested?" {shape: diamond}
stop: "Stop and get help\nKeep every working session open" {shape: rectangle}
mode: "Which mode has been approved?" {shape: diamond}
normal: "Normal mode\nThe host console (DCUI) keeps running\nOnly some users can use it" {shape: rectangle}
strict: "Strict mode\nDCUI is stopped\nLosing vCenter could mean reinstalling the host" {shape: rectangle}
plan: "Does everyone accept the risk?\nHas the recovery plan been tested?" {shape: diamond}
one: "Change one host only\nThen test every way in" {shape: rectangle}

start -> leave: "No"
start -> ready: "Yes"
ready -> stop: "No or not sure"
ready -> mode: "Yes "
mode -> normal: "Normal"
mode -> strict: "Strict"
mode -> stop: "Not sure"
strict -> plan
plan -> stop: "No or not sure "
plan -> one: "Yes  "
normal -> one
one -> stop: "A test fails or isn't clear"
```

*The mode details come from Broadcom's guides. The checks are general safety guidance.*

| Mode | Direct SSH | Direct API | Is vCenter needed? |
|---|---|---|---|
| Disabled | Yes | Yes | No |
| Normal | Only some approved users, and only if SSH is on | Only approved accounts | Usually, but some approved users can use DCUI |
| Strict | Only some approved users, and only if SSH is on | Only approved accounts | Usually. DCUI is stopped |

**What Broadcom says:**

- **Normal mode:** the host's own console (DCUI) keeps running. Users listed in `DCUI.Access`, and Exception Users with administrator rights, can use it. People who can use it can also turn Normal mode off ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **Strict mode:** DCUI is stopped, and Strict mode can only be turned off from the vSphere Client ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **If vCenter is lost in Strict mode:** you can't access the host unless the ESXi Shell and SSH are on **and** Exception Users are set up. **If you can't restore the vCenter connection, you must reinstall the host** ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).
- **Open sessions:** when lockdown mode starts, the host closes sessions for everyone except Exception Users with administrator rights ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **Exception Users:** this list is for service accounts, such as those used for backups. Adding administrators **"defeats the purpose of lockdown mode"** ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).
- **`DCUI.Access`:** this gives emergency DCUI access if vCenter is lost. Its users don't need administrator rights on the host ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).

The 8.0 guide doesn't say what happens if vCenter is lost. Check Broadcom's guide for your exact version.

**Before changing lockdown mode, SSH or the ESXi Shell:**

1. Choose **one host** and check its exact vCenter, owner and version with a second person. Save its current lockdown mode, Exception Users, `DCUI.Access` users, SSH and Shell settings in approved storage.
2. Find everything that signs in to the host directly, including backup, monitoring, hardware and support tools. **Don't remove an account until its owner and the vendor agree.**
3. Check that vCenter is healthy, and that its backup has been restored in a safe test. From separate sessions, test vCenter access and emergency console access. **For Normal mode, confirm that an approved emergency account can use DCUI.**
4. Agree how to recover, and when to stop. **Don't use Strict mode** until Broadcom, the security team and any hardware vendor agree on a tested recovery plan for losing vCenter. Make sure everyone accepts the reinstall risk.
5. Get approval. Use vCenter to change **one setting on one host**, and keep a working vCenter session open.
6. Test vCenter, emergency access, backups, monitoring and support tools from new sessions. **If a check fails, is blank or isn't clear, stop and get help.** Get separate approval before changing another setting or host.


!!! danger "Commands that changed access to hosts removed"
    The old command turned on lockdown mode on **every host in a cluster**. **No other way in was tested first.** **If a change may have started, keep every working vCenter, host and console session open. Don't repeat, undo or extend it.** Contact the VMware and security teams and vendor support. Say which hosts may be affected, and when it happened. Don't turn lockdown mode on or off, choose "Remediate", change maintenance mode, or restart or disconnect hosts on your own. From a **separate** session, test approved vCenter and emergency console access. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If someone may have got in without permission, let the security team lead.** The safety steps are general guidance, not a vendor procedure.

```powershell
# View only: check one host. $conn must be your approved vCenter connection
Get-VMHost -Name "<esxi-host>" -Server $conn -ErrorAction Stop |
    Select-Object Name, @{N="Lockdown";E={$_.ExtensionData.Config.LockdownMode}}
```

**A blank result or an error means the check failed.** A result only shows the current mode. It doesn't prove that emergency access works.


---

## Firewall Hardening

Restrict access to vCenter management interfaces at the network layer:

| Interface | Port | Access Should Be Restricted To |
|---|---|---|
| vSphere Client / API | 443 | Admin jump hosts, automation servers, monitoring |
| VAMI | 5480 | Admin jump hosts only |
| SSH | 22 | Admin jump hosts only; disable when not in use |
| ESXi management | 443, 902 | vCenter appliance IP and admin jump hosts |

Configure host-based firewall rules on ESXi hosts to restrict management traffic:
```bash
# On ESXi host — view firewall rules
esxcli network firewall get
esxcli network firewall ruleset list

# Restrict management traffic to specific subnets
esxcli network firewall ruleset set --ruleset-id sshClient --allowed-all false
esxcli network firewall ruleset allowedip add --ruleset-id sshClient --ip-address 10.0.1.0/24
```


```text title="Expected output"
Enable                           Loaded
------                           ------
true                             true

Name                             Enabled  Implicit
----                             -------  --------
sshServer                        true     false
sshClient                        true     false
nfsClient                        true     false
nfsServer                        false    false
dhcp                             true     false
dns                              true     false
snmp                             true     false
syslog                           true     false
...

(no output — command completes silently)
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown option or malformed command line.` | Verify the ruleset ID exists with `esxcli network firewall ruleset list` and check for typos in the ruleset name. |
    | `Error: The IP address format is invalid.` | Use valid CIDR notation (e.g., `10.0.1.0/24`) or a single IP without a prefix (e.g., `10.0.1.50`). |
---

## Audit Logging Configuration

### vCenter Events Retention

Default event retention is 30 days. Extend for compliance:

**Administration → vCenter Server Settings → Statistics**:
- Set maximum event age to 90 days minimum
- Set maximum task age to 90 days minimum

### Syslog Forwarding to SIEM

```text
VAMI (https://<vcenter>:5480) → Syslog → Add Syslog Server
Protocol: TLS (preferred)
Port: 6514 (TLS) or 514 (UDP)
```

Key events to alert on in SIEM:

| Event | SIEM Alert Priority |
|---|---|
| `com.vmware.sso.LoginFailure` (> 3 in 5 minutes) | High |
| `vim.event.PermissionAddedEvent` | Medium |
| `vim.event.PermissionRemovedEvent` | Medium |
| `vim.event.UserLoginSessionEvent` where user = `administrator@vsphere.local` | High |
| `vim.event.HostAddedEvent` | Low |
| `vim.event.VMRemovedEvent` | Medium |

### vCenter Alarm for Security Events

```powershell
# Create alarm for failed logins (PowerCLI)
$am = Get-View AlarmManager
$as = New-Object VMware.Vim.AlarmSpec
$as.Name = "SSO Login Failure Alert"
$as.Description = "Alert on repeated failed SSO logins"
$as.Enabled = $true
$as.Expression = New-Object VMware.Vim.EventAlarmExpression
$as.Expression.EventType = "com.vmware.sso.LoginFailure"
$as.Expression.Status = "red"
# Note: Full alarm creation via PowerCLI requires detailed AlarmTriggeringAction — use vSphere Client UI for production
```

Simpler approach: **vCenter → Monitor → Alarms → Alarm Definitions → Add** and select event-based trigger.

---

## vCenter Configuration Hardening Checklist

### Network and Access

- [ ] SSH disabled on VCSA (re-enable only for maintenance)
- [ ] Port 5480 (VAMI) restricted to admin subnets at network level
- [ ] Port 443 restricted to required clients (management, monitoring, automation)
- [ ] TLS 1.0 and 1.1 disabled; TLS 1.2+ enforced (verify with openssl)
- [ ] Firewall rules reviewed and documented

### Authentication and Accounts

- [ ] NTP configured (at least 2 sources, matching ESXi host NTP)
- [ ] DNS forward/reverse resolution working for all hosts
- [ ] AD identity source using LDAPS (port 636), not LDAP (port 389)
- [ ] SSO lockout policy: 5 failed attempts, 5-minute lockout
- [ ] `administrator@vsphere.local` password rotated; stored in password vault
- [ ] No named administrator accounts using shared credentials
- [ ] All admin access through named AD accounts or named local accounts
- [ ] Break-glass procedure documented and tested

### Certificates and Encryption

- [ ] Certificate validity checked (> 90 days remaining on all certs)
- [ ] Certificate expiry monitoring in place (alert at 60 days)
- [ ] VMCA root certificate backed up
- [ ] NKP or external KMS configured if VM encryption is required
- [ ] NKP backup downloaded and stored securely

### Monitoring and Logging

- [ ] Syslog forwarding configured to SIEM/log aggregator
- [ ] SMTP relay configured for alarm email notifications
- [ ] vCenter event retention extended to 90 days
- [ ] SIEM alerts configured for failed logins and permission changes
- [ ] Alarm definitions reviewed and email recipients set

### ESXi Host Controls (Managed via vCenter)

- [ ] Normal Lockdown mode enabled on all production hosts
- [ ] SSH disabled on all hosts (enabled only during maintenance)
- [ ] ESXi Shell disabled on all hosts (enabled only during maintenance)
- [ ] Host Profiles in use for consistent security baseline
- [ ] All hosts NTP-synced and using approved NTP servers

---

## Host Profiles for Security Baseline Enforcement

Host Profiles capture the entire ESXi host configuration (including security settings) and enforce it across all hosts in a cluster. Deviations are flagged as non-compliant.

Create a Host Profile: **vCenter → Policies and Profiles → Host Profiles → Extract Profile from Host**

Select a known-good, fully hardened host as the reference. Apply to all cluster hosts via **Policies and Profiles → Attach/Detach Hosts and Clusters**, then use **Check Compliance** to identify drifted hosts.

```powershell
# Check compliance of all hosts against their profile
Get-VMHost | ForEach-Object {
    $profile = Get-VMHostProfile -Entity $_
    if ($profile) {
        Test-VMHostProfileCompliance -VMHost $_ | Select-Object VMHost, ComplianceStatus
    }
}
```

---

## Reference: VMware Security Advisories (VMSA)

Subscribe to VMware security advisories for critical CVE notifications:

- RSS: `https://support.broadcom.com/web/ecx/security-advisory`
- Email alerts: Configure in your Broadcom Support portal profile

Patch response SLAs (align with your security policy):
- **Critical (CVSS 9.0+)**: Apply within 72 hours; emergency patching
- **High (CVSS 7.0–8.9)**: Apply within 30 days
- **Medium and below**: Include in next quarterly patching cycle

## See also

- [vCenter Security — Access Control](../access-control/)
- [vCenter Security — Authentication](../authentication/)
- [vCenter — Health Checks](../../operations/health-checks/)
