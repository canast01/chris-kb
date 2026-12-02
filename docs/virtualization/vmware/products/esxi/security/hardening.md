---
tags:
  - esxi
  - security
  - vmware
  - vsphere-8
description: "Hardening reference covering Firewall Hardening, Advanced Security Settings, Secure Boot, Audit Logging, Host Profile Enforcement and 2 more sections."
---
# ESXi — Hardening

<div class="kb-summary">
Hardening reference covering Firewall Hardening, Advanced Security Settings, Secure Boot, Audit Logging, Host Profile Enforcement and 2 more sections.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>
![ESXi — Hardening](../../../../../assets/virtualization-vmware-esxi-security-hardening.svg)

ESXi Host Hardening Layers

Configure via vCenter: **Host → Configure → Security Profile → Lockdown Mode → Exception Users**

---

## Before you begin

- **Access:** vCenter Administrator role
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Firewall Hardening

```bash
# Check firewall is enabled
esxcli network firewall get
# Expected: Enabled: true, Default Action: DROP

# List all rulesets and their state
esxcli network firewall ruleset list

# Show allowed IPs for a specific ruleset
esxcli network firewall ruleset allowedip list --ruleset-id sshServer

# Restrict SSH access to admin subnet
esxcli network firewall ruleset set --ruleset-id sshServer --allowed-all false
esxcli network firewall ruleset allowedip add --ruleset-id sshServer --ip-address 10.0.1.0/24

# Restrict vSphere Client access
esxcli network firewall ruleset set --ruleset-id webAccess --allowed-all false
esxcli network firewall ruleset allowedip add --ruleset-id webAccess --ip-address 10.0.1.0/24

# Disable unused rulesets (examples)
esxcli network firewall ruleset set --enabled false --ruleset-id ftpClient
esxcli network firewall ruleset set --enabled false --ruleset-id ftpServer
```


```text title="Expected output"
Enabled: true
Default Action: DROP

Name                    Enabled  Ports  Protocols  Direction  Stateless
----------              -------  -----  ---------  ---------  ---------
sshServer               true     22     tcp        inbound    false
webAccess               true     443    tcp        inbound    false
webClient               true     443    tcp        inbound    false
vpxHeartbeats           true     902    tcp        inbound    false
ftpClient               true     20,21  tcp        outbound   false
ftpServer               true     20,21  tcp        inbound    false
...

Ruleset: sshServer
  Allowed IP Addresses: 0.0.0.0/0

(no output — command completes silently)
(no output — command completes silently)
(no output — command completes silently)
(no output — command completes silently)
(no output — command completes silently)
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown option or malformed command line.` | Verify the ruleset ID exists by running `esxcli network firewall ruleset list` and use the exact name from the "Name" column. |
    | `Error: Invalid IP address or CIDR notation.` | Ensure the IP address is in valid CIDR format (e.g., 10.0.1.0/24) and rerun the allowedip add command. |
### Minimum Required Rulesets

| Ruleset | Port | Required For |
|---|---|---|
| `vpxHeartbeats` | TCP 80 | vCenter HA heartbeat |
| `vSphereClient` | TCP 443, 902 | vCenter API and management |
| `ntpClient` | UDP 123 | NTP time sync |
| `syslog` | UDP/TCP 514 | Log forwarding |
| `DHCPv6` | — | Disable if not using IPv6 |
| `vSANTransport` | Various | vSAN cluster traffic (if vSAN enabled) |

Disable all rulesets not in the above list.

---

## Advanced Security Settings

Configure via `esxcli system settings advanced set` or via Host Profile.

| Setting | Recommended Value | ESXCLI Option Path |
|---|---|---|
| Shell idle timeout | 600 seconds | `/UserVars/ESXiShellTimeOut` |
| Shell interactive timeout | 300 seconds | `/UserVars/ESXiShellInteractiveTimeOut` |
| Failed login lockout threshold | 5 attempts | `/Security/AccountLockFailures` |
| Account unlock time | 900 seconds (15 min) | `/Security/AccountUnlockTime` |
| Login banner | Legal warning text | `/Config/Etc/issue` |
| Suppress hyperthreading warning | false | (Leave unset) |

```bash
# Apply security settings
esxcli system settings advanced set -o /UserVars/ESXiShellTimeOut -i 600
esxcli system settings advanced set -o /UserVars/ESXiShellInteractiveTimeOut -i 300
esxcli system settings advanced set -o /Security/AccountLockFailures -i 5
esxcli system settings advanced set -o /Security/AccountUnlockTime -i 900
esxcli system settings advanced set -o /Config/Etc/issue \
  -s "AUTHORISED USERS ONLY. Unauthorised access to this system is prohibited."

# Verify
esxcli system settings advanced list -o /Security/AccountLockFailures
esxcli system settings advanced list -o /UserVars/ESXiShellTimeOut
```


```text title="Expected output"
The set commands return no output on success. The list output shows the option's
current and default values; exact fields vary by host and release. See
https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_system.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown option /Security/AccountLockFailures` | Verify the exact parameter name with `esxcli system settings advanced list | grep -i lock` as option names are case-sensitive and vary by ESXi version. |
    | `Error: Could not connect to the host` | Ensure you are connected to the ESXi host via SSH or that the esxcli command is being run directly on the host with proper authentication. |
---

## Secure Boot

UEFI Secure Boot verifies the bootloader and VIBs are signed by VMware before loading. It prevents unsigned kernel modules from running.

```bash
# Verify Secure Boot is active
/usr/lib/vmware/secureboot/bin/secureBoot.py -s
# Expected: Enabled

# Check whether Secure Boot can be enabled on this host (validation script)
/usr/lib/vmware/secureboot/bin/secureBoot.py -c
```


```text title="Expected output"
-s prints the Secure Boot state (for example "Enabled"). -c reports whether Secure Boot
can be enabled on this host. See Broadcom KB 317698:
https://knowledge.broadcom.com/external/article/317698
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `secureBoot.py: command not found` | Verify the ESXi version supports Secure Boot (6.7+) and the secureboot module is installed with `esxcli software vib list | grep secureboot`. |
    | `Permission denied` | Run the command with root privileges using `sudo` or ensure your user account has administrative permissions on the ESXi host. |
    | `Secure Boot Status: Disabled` | Enable Secure Boot in the ESXi host's BIOS/UEFI firmware settings, then reboot the host for changes to take effect. |
If Secure Boot reports `Disabled`, check the server BIOS/UEFI settings. On an existing host, run the validation script (`secureBoot.py -c`) first, then enable Secure Boot in the server firmware (Broadcom KB 317698: https://knowledge.broadcom.com/external/article/317698).

Secure Boot disallows installation of unsigned VIBs and disallows the `--force` flag that would otherwise bypass the host acceptance level (KB 317698). Check the host acceptance level:

```bash
esxcli software acceptance get
# Must return: VMwareCertified or VMwareAccepted (not CommunitySupported)
```


```text title="Expected output"
VMwareCertified
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Unknown command or namespace software.acceptance.get` | Verify you are running this command on an ESXi host with SSH enabled and proper ESXCLI access; this command requires ESXi 5.0 or later. |
    | `Permission denied` | Ensure your user account has Administrator privileges on the ESXi host or is part of a role with Host.Config.Settings permission. |
---

## Audit Logging

All ESXi security-relevant events must be forwarded off-host. Logs are stored in ramdisk and are **lost on reboot** without syslog forwarding.

| Log | Path | Security-Relevant Content |
|---|---|---|
| auth.log | `/var/log/auth.log` | SSH logins, PAM failures |
| shell.log | `/var/log/shell.log` | ESXi Shell commands |
| hostd.log | `/var/log/hostd.log` | API calls, vCenter agent actions |
| vobd.log | `/var/log/vobd.log` | DCUI logins, hardware events |

### Configure Syslog Forwarding

```bash
# Configure syslog target
esxcli system syslog config set --loghost="tcp://syslog.example.local:514"

# Multiple targets
esxcli system syslog config set \
  --loghost="tcp://syslog1.example.local:514,udp://syslog2.example.local:514"

# Apply config
esxcli system syslog reload

# Verify
esxcli system syslog config get
```


```text title="Expected output"
(no output — command completes silently)
(no output — command completes silently)
(no output — command completes silently)
Loghost: tcp://syslog.example.local:514,udp://syslog2.example.local:514
LogLevel: info
QueueDropMark: 90
Datastore: [] /scratch/log
DefaultRotate: 10
DefaultSize: 1024
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown option --loghost` | Use `esxcli system syslog config set --loghost=` syntax without spaces around the equals sign. |
    | `Error: Unable to resolve hostname syslog.example.local` | Verify DNS resolution on the ESXi host with `nslookup syslog.example.local` and ensure the syslog server hostname is reachable. |
    | `Error: Connection refused to syslog server` | Confirm the syslog daemon is running on the target server and listening on port 514 with `netstat -tuln | grep 514`. |
Configure via Host Profile to apply uniformly across all cluster hosts.

---

## Host Profile Enforcement

Host Profiles enforce the security baseline across all cluster hosts. Deviations are reported as non-compliant.

Security settings captured in a Host Profile:
- SSH and ESXi Shell service state and startup policy
- Firewall ruleset state and allowed IPs
- Advanced settings (shell timeout, lockout thresholds, banner text)
- NTP configuration
- Syslog target
- VIB acceptance level
- Lockdown mode


!!! danger "Host profile command removed"
    The old commands tried to attach one profile to **every host in a cluster**. Parts of the PowerShell were also wrong, so they may have failed or only partly worked. **If a change may have started, keep every working vCenter, host and console session open. Don't repeat, undo or extend it.** Contact the VMware and security teams and vendor support. Say which hosts may be affected, and when it happened. Don't turn lockdown mode on or off, choose "Remediate", change maintenance mode, or restart or disconnect hosts on your own. From a **separate** session, test approved vCenter and emergency console access. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If someone may have got in without permission, let the security team lead.** The safety steps are general guidance, not a vendor procedure.

**To use a host profile safely:**

1. Check the profile against **one host**. Review every difference with the VMware, network, storage and security teams. Applying a profile can change network and storage settings, and may need maintenance mode.
2. Save the host's settings and check its backups. Test emergency access, vSAN health and data protection, and make sure there's enough spare capacity.
3. Plan for maintenance mode, a possible restart and a failed change. Agree when to stop, then get approval.
4. Follow [Broadcom's host profile steps](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-vsphere-with-powercl/vcenter-server-and-host-management/apply-a-host-profile-to-a-host-on-vsphere.html) for your exact version. The current PowerCLI command is `Invoke-VMHostProfile`. **Don't use `-Confirm:$false`.**
5. Change one host, then check its access, networks, storage, vSAN and VMs. **Stop if anything is wrong or unclear.** Get separate approval before changing another host.

**A "compliant" result only compares settings. It doesn't prove that the host is healthy or that you can still get in.**


Run **Check Compliance** after every approved change. If a host doesn't match, **review each difference before changing it**. Don't choose "Remediate" just because the change window is ending.

---

## VIB Acceptance Level Policy

ESXi enforces VIB (driver/plugin) signing requirements through acceptance levels:

| Level | Signing | Production Use |
|---|---|---|
| VMwareCertified | VMware tested and certified | Approved |
| VMwareAccepted | Partner signed; VMware accepted | Approved |
| PartnerSupported | Vendor signed only | Review case-by-case |
| CommunitySupported | No signing | Not in production |

Enforce minimum acceptance level:

```bash
# Check current acceptance level
esxcli software acceptance get

# Set minimum to VMwareAccepted
esxcli software acceptance set --level=VMwareAccepted

# List all installed VIBs and their acceptance level
esxcli software vib list | awk '{print $1, $4}' | sort
```


```text title="Expected output"
Acceptance Level: CommunitySupported
(no output — command completes silently)
esx-ui VMwareAccepted
esx-vsan VMwareAccepted
lsi-mr3 VMwareAccepted
net-bnx2 VMwareAccepted
net-e1000 VMwareAccepted
net-ixgbe VMwareAccepted
sata-ahci VMwareAccepted
...
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown option or flag '--level=VMwareAccepted'` | Use the correct syntax `esxcli software acceptance set --level VMwareAccepted` (space instead of equals sign). |
    | `Error: Access denied` | Run the command with root privileges or ensure your user account has Administrator role on the ESXi host. |
Any VIB with `CommunitySupported` acceptance level in production should be removed or replaced with a supported alternative.

---

## TPM 2.0 and Attestation

vSphere 7.0+ supports TPM 2.0 host attestation, which verifies the ESXi host's boot measurements have not changed since the last known-good state.

Requirements:
- Physical TPM 2.0 chip in the server
- UEFI Secure Boot enabled
- vSphere Trust Authority (optional — adds attestation enforcement)

```bash
# Trusted boot status (TPM, DRTM) from ESXi Shell
esxcli hardware trustedboot get

# Encryption mode and policy (secure ESXi configuration)
esxcli system settings encryption get
```


```text title="Expected output"
Output varies by host and TPM hardware; see the ESXCLI reference:
https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_hardware.html
https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_system.html
```

View in vCenter: **Host → Configure → System → TPM**

If TPM attestation fails, investigate recent firmware or BIOS changes. A failed attestation indicates the host's boot chain has changed — investigate before trusting the host.

## See also

- [ESXi Access Control](../access-control/)
- [ESXi — Authentication](../authentication/)
- [ESXi — Health Checks](../../operations/health-checks/)
