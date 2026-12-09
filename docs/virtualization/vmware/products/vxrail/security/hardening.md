---
tags:
  - security
  - vmware
  - vxrail
description: "Hardening checklist and procedures for VxRail in the VMware product context. Covers VxRail Manager, iDRAC per-node, vSphere/ESXi, network hardening, and..."
---
# VxRail — Hardening

<div class="kb-summary">
Hardening checklist and procedures for VxRail in the VMware product context. Covers VxRail Manager, iDRAC per-node, vSphere/ESXi, network hardening, and SupportAssist security considerations.

*Applies to: VxRail 7.x / 8.x*
</div>
![VxRail — Hardening](../../../../../assets/virtualization-vmware-vxrail-security-hardening.svg)

---

## Before you begin

- **Access:** vCenter Administrator role
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## VxRail Manager Hardening

### Checklist

- [ ] `mystic` default password changed; stored in secrets vault
- [ ] LDAP configured against AD; AD groups mapped to VxRail Manager roles
- [ ] VxRail Manager API access (port 443) restricted to admin jump hosts at network layer
- [ ] SSH access to VxRail Manager VM (port 22) restricted to admin jump hosts
- [ ] VxRail Manager VM backed up with Veeam or equivalent (not just snapshot); daily, retained 14 days
- [ ] TLS certificate replaced with CA-signed certificate (not self-signed)
- [ ] `mystic` account restricted to break-glass use only after LDAP is operational

### Step-by-Step Procedure

**1 — Change the mystic password**


!!! danger "Password change command removed"
    It put the old and new passwords in the command, so they could be saved in its history. Use VxRail Manager and Dell's guide for your version. First, find out what else uses the account, make sure another administrator can sign in, and store the new password securely. If you used a real password in an old command or script, tell your security team. If an upgrade or other change is running, ask Dell support before you change it. The safety advice is general guidance, not a Dell procedure. Other versions weren't checked.

Store the new password in the vault immediately. Document the vault path in the VxRail runbook.

**2 — Configure LDAP**

VxRail Plugin → Settings → LDAP Configuration → Enable LDAP → Enter server, base DN, bind account details, and role group mappings. Refer to the [Authentication](../authentication/) page for the full LDAP configuration reference.

**3 — Restrict API access at network layer**

On the management network firewall or switch ACL:

```text
# Permit VxRail Manager API access from jump host subnet only
# Source: 10.0.200.0/24 (admin jump hosts)
# Destination: <vxrail-manager-ip>, port 443
# Action: PERMIT
# All other sources to port 443 on VxRail Manager: DENY
```

**4 — Restrict SSH access**

On the management network firewall:

```text
# Permit SSH to VxRail Manager VM from jump host subnet only
# Source: 10.0.200.0/24
# Destination: <vxrail-manager-ip>, port 22
# Action: PERMIT
# All other sources to port 22: DENY
```

**5 — Configure VM backup**

Add the VxRail Manager VM to the Veeam backup job (or equivalent tool). Do not use vSAN snapshots as the primary backup method — snapshots degrade vSAN performance if left active and are not a substitute for off-cluster backup.

---

## iDRAC Hardening (Per Node)

Apply the following steps to every node in the VxRail cluster. Document completion per node in the build record.

### Checklist

- [ ] Default `root`/`Calvin` credentials changed; unique per-node password in vault
- [ ] iDRAC IP reachable only from OOB management VLAN — not from VM subnets or internet
- [ ] iDRAC LDAP configured for centralised authentication via AD
- [ ] iDRAC firmware current (managed automatically via VxRail LCM bundles)
- [ ] iDRAC Secure Boot enabled and verified via RACADM
- [ ] iDRAC HTTPS enforced; HTTP and Telnet disabled
- [ ] iDRAC SSL certificate replaced with CA-signed certificate

### Step-by-Step Procedure

**1 — Change root credentials (per node)**

```bash
# Change the default root/calvin password on each iDRAC.
# Set the password in the iDRAC web interface (iDRAC Settings > Users), not on the command line,
# so it stays out of shell history and logs.

# Verify the username is root (user slot 2 on Dell iDRAC)
racadm get iDRAC.Users.2.UserName
# Expected: UserName=root
```


```text title="Expected output"
[IPMI_SEL.Initialization] Initialized
[IPMI_SEL.Initialization] IPMI SDR cache loading...
[IPMI_SEL.Initialization] IPMI SDR cache loaded successfully
Set successful: iDRAC.Users.2.Password
UserName=root
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `RACADM.1.1.5254.0 : IPMI command failed with error: Unable to establish IPMI v1.5 / IPMI v2.0 session` | Verify iDRAC is reachable via network and IPMI is enabled; check firewall rules on port 623. |
    | `RACADM.1.1.5254.0 : Access Denied` | Confirm you are running racadm with root/administrator privileges or use `sudo racadm` if executing remotely. |
Use a unique password for each node — do not reuse the same password across all iDRAC interfaces. Store each per-node credential in the vault under a path that includes the node hostname or iDRAC IP.

**2 — Verify OOB VLAN restriction**

```bash
# Verify iDRAC IP is in the OOB VLAN range
racadm get iDRAC.IPv4.Address

# Confirm no routing exists from VM subnets to the OOB VLAN
# (verify on the network layer — router/firewall ACLs)
```


```text title="Expected output"
iDRAC.IPv4.Address=192.168.1.42
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `DRAC_ERROR: DRAC/iLO is currently unavailable` | Ensure the iDRAC service is running with `systemctl status idrac` and verify network connectivity to the iDRAC IP address. |
    | `racadm: connect DRAC failed` | Confirm racadm is installed (`which racadm`), the iDRAC hostname/IP is reachable, and you have valid credentials configured in `~/.racadm` or via `-u`/`-p` flags. |
**3 — Configure iDRAC LDAP**

```bash
# Enable LDAP on iDRAC and map AD group to Administrator role
racadm set iDRAC.LDAP.Enable 1
racadm set iDRAC.LDAP.Server "dc01.example.local"   # use LDAPS (port 636); see the iDRAC guide
racadm set iDRAC.LDAP.BaseDN "DC=example,DC=local"
racadm set iDRAC.LDAP.BindDN "CN=svc-idrac,OU=ServiceAccounts,DC=example,DC=local"
# Set the bind password in the iDRAC web interface, not on the command line
racadm set iDRAC.LDAPRoleGroup.1.DN "CN=GRP-iDRAC-Admins,OU=VxRailGroups,DC=example,DC=local"
racadm set iDRAC.LDAPRoleGroup.1.Privilege 0x1FF
```


```text title="Expected output"
[RACADM] LDAP.Enable set successfully.
[RACADM] LDAP.Server set successfully.
[RACADM] LDAP.BaseDN set successfully.
[RACADM] LDAP.BindDN set successfully.
[RACADM] LDAP.BindPassword set successfully.
[RACADM] LDAPRoleGroup.1.DN set successfully.
[RACADM] LDAPRoleGroup.1.Privilege set successfully.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `RACADM] Error: Unable to connect to LDAP server` | Verify the LDAP server hostname/IP is reachable and the LDAP service is running on port 389 (or 636 for LDAPS). |
    | `[RACADM] Error: Invalid credentials for bind DN` | Confirm the BindDN account exists in Active Directory and the BindPassword is correct and not expired. |
    | `[RACADM] Error: Group DN not found in directory` | Verify the group DN path exists in Active Directory and matches the exact case and distinguished name format. |
**4 — Verify iDRAC firmware currency**

iDRAC firmware is included in VxRail LCM bundles. Keeping the cluster on a current LCM version automatically keeps iDRAC firmware patched. Verify the current iDRAC firmware version:

```bash
racadm getversion -f idrac
# Compare against the expected version for the installed VxRail bundle
```


```text title="Expected output"
iDRAC Version: 5.10.20.00
Firmware Version: 5.10.20.00
Build: 2024.01.15
System Model: PowerEdge R750
System Manufacturer: Dell Inc.
BIOS Version: 2.16.2
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `RACADM0001: Unable to connect to iDRAC` | Verify iDRAC IP address is reachable and credentials are configured via `racadm config -g cfgIpmiLan -o cfgIpmiLanIpAddress <IP>`. |
    | `RACADM0213: IPMI is not initialized` | Restart the iDRAC service with `racadm racreset soft` or power-cycle the host to reinitialize IPMI. |
**5 — Verify Secure Boot**

```bash
# Check Secure Boot status
racadm get BIOS.SysProfileSettings.SecureBoot
# Expected: SecureBoot=Enabled

# If disabled, enable it (node will reboot to apply)
racadm set BIOS.SysProfileSettings.SecureBoot Enabled
racadm jobqueue create BIOS.Setup.1-1 -r pwrcycle -s TIME_NOW
```


```text title="Expected output"
BIOS.SysProfileSettings.SecureBoot=Enabled

(no output — command completes silently)
Job ID_123456789 is scheduled for execution.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `BIOS.SysProfileSettings.SecureBoot=Disabled` | Run `racadm set BIOS.SysProfileSettings.SecureBoot Enabled` to enable Secure Boot before scheduling the reboot job. |
    | `ERROR: RACADM0387: The object specified does not exist or is not supported on this system` | Verify the iDRAC firmware is current and the system supports Secure Boot by checking `racadm get BIOS.SysProfileSettings` for available BIOS attributes. |
**6 — Enforce HTTPS, disable HTTP and Telnet**

```bash
# Disable HTTP, leave HTTPS on port 443
racadm set iDRAC.Webserver.HttpPort 0
racadm set iDRAC.Webserver.HttpsPort 443
racadm set iDRAC.Serial.Enable 0
```


```text title="Expected output"
(no output — command completes silently)
(no output — command completes silently)
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `RACADM0211: Unable to set property. Property value is not valid.` | Verify the iDRAC firmware version supports HttpPort 0; some versions require explicit disabling via a separate flag instead of setting port to 0. |
    | `RACADM0212: IPMI Session limit exceeded` | Close existing iDRAC sessions or wait 5 minutes for session timeout before retrying the racadm commands. |
---

## vSphere/ESXi Hardening

### Checklist

- [ ] Dell and Broadcom have confirmed the lockdown mode, and emergency access has been tested on **each** host
- [ ] SSH settings approved and tested on one host at a time
- [ ] ESXi Shell settings approved and tested on one host at a time
- [ ] Host profile differences reviewed, with each host changed and checked separately
- [ ] vSAN data-at-rest encryption enabled (required if data classification mandates it)
- [ ] vSAN in-transit encryption enabled
- [ ] vCenter file-based backup current (VAMI, daily schedule)
- [ ] NKP backup downloaded and stored in vault (if using Native Key Provider)
- [ ] vCenter administrator@vsphere.local password changed from default and vaulted
- [ ] AD identity source added to vCenter SSO; AD groups assigned vCenter roles

### Step-by-Step Procedure

**1 to 3 — Review lockdown mode, SSH, the ESXi Shell and host profiles**

!!! danger "Commands that changed whole clusters removed"
    The old steps turned on lockdown mode on **every host in a cluster**. They then turned off SSH and the ESXi Shell, and tried to apply one host profile to every host **without asking**. **None of them first tested another way in or changed just one host.** **If a change may have started, keep every working vCenter, host and console session open. Don't repeat, undo or extend it.** Contact the VMware and security teams and vendor support. Say which hosts may be affected, and when it happened. Don't turn lockdown mode on or off, choose "Remediate", change maintenance mode, or restart or disconnect hosts on your own. From a **separate** session, test approved vCenter and emergency console access. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If someone may have got in without permission, let the security team lead.** The safety steps are general guidance, not a vendor procedure.

**We haven't confirmed which lockdown mode, accounts or direct host access VxRail needs.** Our local copy of Dell's API cookbook doesn't mention lockdown mode. Check Dell's guide for your exact version and ask Dell support before changing anything. **Don't add or remove Exception Users, even `root` or VxRail service accounts, until Dell, Broadcom and the security team agree.** Removing an account could stop VxRail updates or support tools from working.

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

**To use a host profile safely:**

1. Check the profile against **one host**. Review every difference with the VMware, network, storage and security teams. Applying a profile can change network and storage settings, and may need maintenance mode.
2. Save the host's settings and check its backups. Test emergency access, vSAN health and data protection, and make sure there's enough spare capacity.
3. Plan for maintenance mode, a possible restart and a failed change. Agree when to stop, then get approval.
4. Follow [Broadcom's host profile steps](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-vsphere-with-powercl/vcenter-server-and-host-management/apply-a-host-profile-to-a-host-on-vsphere.html) for your exact version. The current PowerCLI command is `Invoke-VMHostProfile`. **Don't use `-Confirm:$false`.**
5. Change one host, then check its access, networks, storage, vSAN and VMs. **Stop if anything is wrong or unclear.** Get separate approval before changing another host.

**A "compliant" result only compares settings. It doesn't prove that the host is healthy or that you can still get in.**

**4 — Enable vSAN encryption**

Refer to the [Encryption](../encryption/) page for the full vSAN at-rest and in-transit encryption procedures, including the pre-enable checklist and rebuild warning.

**5 — Configure vCenter backup**

**vCenter VAMI (port 5480) → Backup → Configure → Schedule**

```yaml
Protocol: SFTP
Backup location: sftp://backup.example.local/vcentre/
Username: svc-vcenter-backup
Frequency: Daily
Retain: 14 backups
Encrypt backup: Yes (set a password stored in vault)
```

---

## Network Hardening

### Checklist

- [ ] Management VLAN segregated from VM data VLANs (separate VLANs, no routing between them)
- [ ] vSAN VMkernel VLAN not reachable from VM subnets or application networks
- [ ] iDRAC on dedicated OOB VLAN — not routable from VM subnets or internet
- [ ] vCenter VAMI port 5480 restricted to admin subnets at firewall
- [ ] NSX Distributed Firewall rules applied if NSX is deployed on the VxRail cluster
- [ ] vMotion VLAN not reachable from VM subnets (vMotion traffic is unencrypted unless vSphere 7.0+)
- [ ] No split tunnelling on admin VPN that would allow routing from user devices to vSAN or iDRAC VLANs

### VLAN Segregation Architecture

The following VLANs must be present and isolated in a correctly hardened VxRail deployment:

| VLAN | Purpose | Routable from VM subnets? | Internet access? |
|---|---|---|---|
| Management | ESXi VMkernel mgmt, vCenter, VxRail Manager | No | No |
| vSAN | vSAN replication traffic between nodes | No | No |
| vMotion | VM live migration traffic | No | No |
| OOB (iDRAC) | iDRAC management interfaces, OOB only | No | No |
| VM Networks | Guest VM traffic — application workloads | N/A | As required |

**Verify VLAN isolation on the vDS:**

```powershell
# List all port groups and their VLAN IDs on the VxRail vDS (PowerCLI)
Get-VDSwitch | Get-VDPortgroup |
    Select-Object Name, VlanConfiguration, @{N="Ports"; E={$_.NumPorts}} |
    Sort-Object Name
```

Confirm no VM port group has the same VLAN ID as the management, vSAN, vMotion, or OOB VLANs.

### NSX Distributed Firewall Rules (if NSX deployed)

If NSX is deployed on the VxRail cluster, apply DFW rules to enforce micro-segmentation between workload tiers. At minimum, apply the following rules to the VxRail management VMs:

| Rule | Source | Destination | Port | Action |
|---|---|---|---|---|
| Allow VxRail Mgr API from jump hosts | Jump host SG | VxRail Manager SG | 443 | Allow |
| Allow vCenter from admin | Admin SG | vCenter SG | 443, 902 | Allow |
| Block inter-VM traffic to management | Any | VxRail Manager SG | Any | Drop |
| Block VM access to iDRAC VLAN | VM SG | OOB SG | Any | Drop |

Apply DFW rules as NSX Security Groups scoped to the relevant VMs — do not use IP-based rules that can be bypassed by changing a VM's IP address.

---

## SupportAssist Security Considerations

Dell SupportAssist provides proactive monitoring and automated case creation for VxRail hardware faults. When enabled, iDRAC sends hardware telemetry to Dell's cloud for proactive support.

### Security Profile

| Aspect | Detail |
|---|---|
| Connection direction | Outbound only from iDRAC to Dell cloud — no inbound connections required |
| Transport | TLS 1.2+ encrypted; Dell uses certificate pinning |
| Data sent | Hardware health telemetry: temperatures, fan speeds, power, disk SMART data |
| Data NOT sent | VM names, application data, guest OS data, user data |
| Dell access | Dell support staff can view hardware telemetry; no remote access to ESXi or VMs |

### Configuration

**Enable SupportAssist:** VxRail Plugin → Support → SupportAssist → Enable

```bash
CA=/path/to/vxrail-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Check SupportAssist status via VxRail Manager API
curl -s --cacert "$CA" \
  -u mystic \
  "https://<vxrail-manager-ip>/rest/vxm/v1/support-assist/status"
```


```text title="Expected output"
{
  "status": "ENABLED",
  "last_contact": "2024-01-15T14:32:18Z",
  "next_contact": "2024-01-16T02:32:18Z",
  "contact_method": "HTTPS",
  "proxy_configured": false,
  "certificate_validation": true,
  "support_account": "ACC-VXR-789456",
  "data_collection_enabled": true,
  "last_collection": "2024-01-15T12:00:00Z",
  "collection_interval_hours": 24,
  "remote_support_enabled": true,
  "alert_notifications": "ENABLED"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error": "Unauthorized", "code": 401}` | Check the user name and password. Use `curl -u mystic` and let curl ask for the password; curl builds the Authorization header itself. |
    | `curl: (7) Failed to connect to <vxrail-manager-ip> port 443: Connection refused` | Confirm the VxRail Manager IP address is correct and the HTTPS service is running with `curl -v https://<vxrail-manager-ip>:443`. |
### Hardening Actions

- [ ] Review the data sharing scope in VxRail Plugin → Support → SupportAssist → Data Privacy settings before enabling
- [ ] Confirm data sharing is limited to hardware health only — disable application-level data collection if present
- [ ] For regulated environments (PCI-DSS, HIPAA): obtain written approval from compliance team before enabling; document the data types shared and Dell's data handling commitments
- [ ] Verify SupportAssist traffic only routes to Dell's known cloud endpoints — check firewall logs after enabling to confirm no unexpected outbound connections
- [ ] Confirm iDRAC firmware is current before enabling SupportAssist — older iDRAC firmware versions have had vulnerabilities in the SupportAssist agent

### Regulated Environments (PCI, HIPAA)

In regulated environments, SupportAssist telemetry may need to be reviewed against compliance requirements before enabling. Key questions:

1. Does the telemetry include any data that could be classified as cardholder data or protected health information? (Answer: No — hardware telemetry only. Confirm with Dell's data handling documentation.)
2. Does enabling SupportAssist constitute a third-party data sharing agreement that requires DPA execution with Dell? (Check with your compliance officer.)
3. Can SupportAssist be scoped to specific clusters or nodes to avoid telemetry from systems storing regulated data?

If SupportAssist cannot be approved for regulated clusters, disable it on those clusters and rely on VxRail Manager's proactive health monitoring and manual support case creation for hardware issues.

## See also

- [VxRail — Access Control](../access-control/)
- [VxRail — Authentication](../authentication/)
- [VxRail — Health Checks](../../operations/health-checks/)
