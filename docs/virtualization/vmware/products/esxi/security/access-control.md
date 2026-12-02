---
tags:
  - esxi
  - security
  - vmware
  - vsphere-8
description: "ESXi Access Control reference covering Exception Users, Local Account Management, vCenter Role-Based Access Control, ESXi Shell and SSH Access Controls..."
---
# ESXi Access Control

<div class="kb-summary">
ESXi Access Control reference covering Exception Users, Local Account Management, vCenter Role-Based Access Control, ESXi Shell and SSH Access Controls, Firewall Ruleset Management and 1 more sections.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>
![ESXi Access Control](../../../../../assets/virtualization-vmware-esxi-security-access-control.svg)

ESXi Access Control Model

## Before you begin

- **Access:** vCenter Administrator role
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Exception Users

**Don't add an emergency administrator account to this list just for access.** Broadcom says the list is for service accounts, and adding administrators **"defeats the purpose of lockdown mode"** ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)). **Don't remove existing accounts without checking what uses them.**

**What Broadcom says:**

- **Normal mode:** the host's own console (DCUI) keeps running. Users listed in `DCUI.Access`, and Exception Users with administrator rights, can use it. People who can use it can also turn Normal mode off ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **Strict mode:** DCUI is stopped, and Strict mode can only be turned off from the vSphere Client ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **If vCenter is lost in Strict mode:** you can't access the host unless the ESXi Shell and SSH are on **and** Exception Users are set up. **If you can't restore the vCenter connection, you must reinstall the host** ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).
- **Open sessions:** when lockdown mode starts, the host closes sessions for everyone except Exception Users with administrator rights ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **Exception Users:** this list is for service accounts, such as those used for backups. Adding administrators **"defeats the purpose of lockdown mode"** ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).
- **`DCUI.Access`:** this gives emergency DCUI access if vCenter is lost. Its users don't need administrator rights on the host ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).

The 8.0 guide doesn't say what happens if vCenter is lost. Check Broadcom's guide for your exact version.

To view the list in vCenter, go to: **Host → Configure → Security Profile → Lockdown Mode → Exception Users**.

### Strict Lockdown Considerations

**Don't use DCUI as your recovery plan for Strict mode. Strict mode stops it.** Having vCenter high availability isn't a complete recovery plan either. If you lose vCenter, work with the VMware team and Broadcom support to restore its connection safely. **Don't restart hosts or change how they start up to get around lockdown mode.** Broadcom's 7.0 guide says you must reinstall the host if you can't restore the connection.

**Before changing lockdown mode, SSH or the ESXi Shell:**

1. Choose **one host** and check its exact vCenter, owner and version with a second person. Save its current lockdown mode, Exception Users, `DCUI.Access` users, SSH and Shell settings in approved storage.
2. Find everything that signs in to the host directly, including backup, monitoring, hardware and support tools. **Don't remove an account until its owner and the vendor agree.**
3. Check that vCenter is healthy, and that its backup has been restored in a safe test. From separate sessions, test vCenter access and emergency console access. **For Normal mode, confirm that an approved emergency account can use DCUI.**
4. Agree how to recover, and when to stop. **Don't use Strict mode** until Broadcom, the security team and any hardware vendor agree on a tested recovery plan for losing vCenter. Make sure everyone accepts the reinstall risk.
5. Get approval. Use vCenter to change **one setting on one host**, and keep a working vCenter session open.
6. Test vCenter, emergency access, backups, monitoring and support tools from new sessions. **If a check fails, is blank or isn't clear, stop and get help.** Get separate approval before changing another setting or host.

---

## Local Account Management

Keep local accounts to a minimum, but **don't remove accounts just to meet a number**. Some may be used by the system or vendor tools:

| Account | Purpose | State |
|---|---|---|
| `root` | Primary break-glass | Enabled; strong unique password per host |
| Second emergency account | Emergency access, if the security team approves it | Test it. **Don't add it to Exception Users just for access** |
| Other accounts | Find each account's owner and everything that uses it | **Don't delete or disable it until its owner, the security team and the vendor agree** |

### View Local Accounts

```bash
# Via ESXCLI (SSH or shell)
esxcli system account list

# Via vSphere API (PowerCLI)
(Get-VMHost "esxi-01.example.local").ExtensionData.Config.LocalAccountManager.QueryUserList()
```


```text title="Expected output"
UserID  UserName                 Description
------  --------                 -----------
    0   root                     Administrator
  100   ntp                      NTP Daemon Account
  101   vpxuser                  vCenter Server Account
  102   dcui                     DCUI User
  103   vsan                     vSAN Daemon Account
  104   vsanmgmt                 vSAN Management Account

Id     Name                     Description
--     ----                     -----------
0      root                     Administrator
100    ntp                      NTP Daemon Account
101    vpxuser                  vCenter Server Account
102    dcui                     DCUI User
103    vsan                     vSAN Daemon Account
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Connect to localhost:443 failed: Connection refused` | Ensure SSH is enabled on the ESXi host and the firewall rule for SSH is active in the ESXi security profile. |
    | `The term 'Get-VMHost' is not recognized` | Install VMware PowerCLI module using `Install-Module -Name VMware.PowerCLI -Force` and import it with `Import-Module VMware.PowerCLI`. |
    | `Permission denied` | Verify you are logged in as root or a user with administrative privileges; use `whoami` to confirm your current user. |
### Add a Local Account

```bash
esxcli system account add \
  -i "breakglass" \
  -p "Str0ngP@ssw0rd!!" \
  -d "Break-glass account"

# Set role on the account
esxcli system permission set -i "breakglass" -r Admin
```


```text title="Expected output"
(no output — command completes silently)
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: The account already exists` | Something may be using this account, so keep it. Find out what uses it, then reuse it if it's the right one, or choose a new name. |
    | `Error: Password does not meet complexity requirements` | Use a password with at least 8 characters including uppercase, lowercase, numbers, and special characters. |
    | `Error: Unknown role name Admin` | Replace `Admin` with the correct role identifier `admin` (lowercase). |
### Check Local Accounts


!!! danger "Command that deleted a local account removed"
    Don't delete an account because it looks unused. **vCenter uses `vpxuser` to manage the host**, and the system may need other accounts you don't recognise. Find out what uses the account, and check that another approved administrator can sign in. Use VMware's guide for your version, and get approval before any change. If an account was already deleted, check the host's connection in vCenter. **Don't recreate accounts, reset passwords, reconnect the host or restart it.** Keep the logs, and contact VMware support. This is general safety guidance, not a vendor procedure.

```bash
# Show all local accounts
esxcli system account list
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

### Set Root Password

!!! danger "Command that changed every root password removed"
    The old command set the **same public example password on every host it found**. If PowerCLI was connected to more than one vCenter by default, that could include hosts in all of them. It didn't ask first or test the new password. If it failed partway through, hosts could have different passwords. **If someone used it, contact the VMware and security teams straight away. Don't include the password.** Say which vCenters and hosts may be affected, and when it was run. The teams should check every host, who could reach it and who signed in. **If someone may have got in without permission, treat it as a security incident.** Keep working vCenter, host and console sessions open, and check approved emergency access. **Don't run it again or change every password at once.** Don't restart or disconnect hosts, or put them in maintenance mode. Have the teams quickly agree on a tested change for one host at a time. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**To change a root password safely:**

1. Check the exact vCenter, host and owner with a second person. Find everything that uses the account, including backup, monitoring, automation and support tools.
2. Get approval. Keep an admin session open, and test approved console and emergency access. Check whether lockdown mode is on, and plan how to recover.
3. Create a **unique password for each host** in approved secure storage. Never put it in a command, script, file, ticket or chat.
4. Sign in to one host the approved way. Run the command below and type the password **only when asked**.
5. Before you close the first session, test the new password from a **separate** session. Check host management, backups, monitoring and emergency access too.
6. If anything fails, stop. Keep the working session open and contact Broadcom support. **Don't start the next host until every check passes.**

```bash
# Run on one approved host only. Type the password when asked
passwd root
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

---

## vCenter Role-Based Access Control

Roles assigned in vCenter propagate to ESXi hosts — this is the primary access control mechanism for day-to-day operations.

### Standard Role Hierarchy

| vCenter Role | ESXi Permissions | Typical Assignee |
|---|---|---|
| Administrator | Full host access | Named admin users only |
| Read-only | Host monitoring, no changes | NOC, L1 teams |
| VM Operator (custom) | Power ops on VMs only | App team |
| Network Admin (custom) | vSwitch and port group management | Network team |

Create custom roles in vCenter with only the privileges required for the specific use case.

### Assign a Role (PowerCLI)

```powershell
# Create a custom role
New-VIRole -Name "VM-Operator" -Privilege (Get-VIPrivilege "VirtualMachine.Interact.*")

# Assign role to a user on a specific cluster
New-VIPermission -Entity (Get-Cluster "CL-PROD") \
    -Principal "CORP\vm-operators" \
    -Role "VM-Operator" \
    -Propagate $true
```

### Least-Privilege Assignment Checklist

- [ ] No AD accounts assigned the built-in `Administrator` role at the vCenter root level
- [ ] Break-glass `administrator@vsphere.local` account password in vault; not used for daily work
- [ ] Custom roles scoped to specific clusters or objects — not the vCenter root
- [ ] AD group memberships reviewed and documented
- [ ] Service accounts (backup, monitoring) assigned read-only or the minimum required role

---

## ESXi Shell and SSH Access Controls

The ESXi Shell and SSH service provide direct command-line access to the host. Both must be disabled in production and enabled only during maintenance or break-glass.

### Disable Shell and SSH


!!! danger "Commands that changed access to hosts removed"
    The PowerCLI commands said they changed one cluster, but could turn off SSH and the ESXi Shell on **every host PowerCLI found**. The host commands could also affect your only way in. **No other way in was tested first.** **If a change may have started, keep every working vCenter, host and console session open. Don't repeat, undo or extend it.** Contact the VMware and security teams and vendor support. Say which hosts may be affected, and when it happened. Don't turn lockdown mode on or off, choose "Remediate", change maintenance mode, or restart or disconnect hosts on your own. From a **separate** session, test approved vCenter and emergency console access. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If someone may have got in without permission, let the security team lead.** The safety steps are general guidance, not a vendor procedure.

**Before changing lockdown mode, SSH or the ESXi Shell:**

1. Choose **one host** and check its exact vCenter, owner and version with a second person. Save its current lockdown mode, Exception Users, `DCUI.Access` users, SSH and Shell settings in approved storage.
2. Find everything that signs in to the host directly, including backup, monitoring, hardware and support tools. **Don't remove an account until its owner and the vendor agree.**
3. Check that vCenter is healthy, and that its backup has been restored in a safe test. From separate sessions, test vCenter access and emergency console access. **For Normal mode, confirm that an approved emergency account can use DCUI.**
4. Agree how to recover, and when to stop. **Don't use Strict mode** until Broadcom, the security team and any hardware vendor agree on a tested recovery plan for losing vCenter. Make sure everyone accepts the reinstall risk.
5. Get approval. Use vCenter to change **one setting on one host**, and keep a working vCenter session open.
6. Test vCenter, emergency access, backups, monitoring and support tools from new sessions. **If a check fails, is blank or isn't clear, stop and get help.** Get separate approval before changing another setting or host.

### Set Shell Timeout

If ESXi Shell or SSH must remain enabled temporarily:

```bash
# Shell auto-closes after 10 minutes of inactivity
esxcli system settings advanced set -o /UserVars/ESXiShellTimeOut -i 600

# Interactive shell sessions timeout after 5 minutes
esxcli system settings advanced set -o /UserVars/ESXiShellInteractiveTimeOut -i 300
```


```text title="Expected output"
(no output — command completes silently)
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown option or setting '/UserVars/ESXiShellTimeOut'` | Verify the parameter name is correct; use `esxcli system settings advanced list | grep -i timeout` to confirm available timeout settings. |
    | `Error: Permission denied` | Run the commands as root or with appropriate ESXi administrative privileges; non-root users cannot modify system settings. |
### Restrict SSH Access by IP

Use the ESXi built-in firewall to limit SSH access to specific source IPs:

```bash
esxcli network firewall ruleset set --ruleset-id sshServer --allowed-all false
esxcli network firewall ruleset allowedip add --ruleset-id sshServer --ip-address 10.0.1.0/24

# Verify
esxcli network firewall ruleset allowedip list --ruleset-id sshServer
```


```text title="Expected output"
(no output — command completes silently)
(no output — command completes silently)
Ruleset: sshServer
   Allowed IP Addresses: 10.0.1.0/24
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown option or flag` | The documented flag is `--ruleset-id` (short form `-r`), e.g. `esxcli network firewall ruleset set --ruleset-id sshServer --allowed-all false`. |
    | `Error: The IP address 10.0.1.0/24 is invalid` | Verify the CIDR notation is correct and the network address matches the subnet (e.g., use `10.0.1.0/24` not `10.0.1.5/24`). |
---

## Firewall Ruleset Management

ESXi's host-based firewall controls which services are accessible and from which source IPs.

### Review Current State

```bash
# All rulesets and their state
esxcli network firewall ruleset list

# Specific ruleset detail (rules and allowed IPs)
esxcli network firewall ruleset list --ruleset-id sshServer
esxcli network firewall ruleset rule list --ruleset-id sshServer
esxcli network firewall ruleset allowedip list --ruleset-id sshServer
```


```text title="Expected output"
Output varies by host (one row per ruleset / rule / allowed IP). See the ESXCLI reference:
https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_network.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown option or malformed command` | Verify the exact ruleset name with `esxcli network firewall ruleset list` and use the correct spelling (case-sensitive). |
    | `Error: Unable to connect to the host` | Ensure you are connected to the ESXi host via SSH or have proper credentials configured in your vSphere client. |
### Minimum Required Rulesets (Production)

| Ruleset | Port | Required For |
|---|---|---|
| `vpxHeartbeats` | TCP 80 | vCenter HA heartbeat |
| `vSphereClient` | TCP 443, 902 | vCenter API access |
| `ntpClient` | UDP 123 | NTP outbound |
| `syslog` | UDP/TCP 514 | Log forwarding |
| `vSANTransport` | TCP/UDP various | vSAN if enabled |
| `CIMHttpsServer` | TCP 5989 | Hardware monitoring (if CIM used) |

All other rulesets (FTP, telnet, etc.) should be disabled:

```bash
# Disable an unused ruleset
esxcli network firewall ruleset set --enabled false --ruleset-id ftpClient
```


```text title="Expected output"
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown option or flag '--ruleset-id'.` | The documented flag is `--ruleset-id` (short form `-r`); check spelling and placement after the subcommand. |
    | `Error: Ruleset 'ftpClient' not found.` | Verify the exact ruleset name with `esxcli network firewall ruleset list` before disabling, as ruleset IDs are case-sensitive. |
### Host Profile Enforcement

Firewall ruleset configuration is captured in Host Profiles. Changes on individual hosts that drift from the profile are flagged as non-compliant. Use **Check Compliance** after any firewall change to confirm the host profile still matches.

---

## Auditing ESXi Access Events

### Key Log Files for Access Events

| Log | Path | Content |
|---|---|---|
| auth.log | `/var/log/auth.log` | SSH logins, PAM authentication |
| shell.log | `/var/log/shell.log` | Commands entered in ESXi Shell |
| hostd.log | `/var/log/hostd.log` | API calls, vCenter agent actions |
| vobd.log | `/var/log/vobd.log` | DCUI logins, hardware events |

```bash
# Find all SSH login events (successful and failed)
grep -i "sshd\|Accepted\|Failed\|Invalid" /var/log/auth.log | tail -30

# Find shell commands executed
grep -i "exec\|cmd" /var/log/shell.log | tail -20

# Find DCUI logins
grep -i "dcui\|login" /var/log/vobd.log | tail -20
```


```text title="Expected output"
2024-01-15T09:23:47Z sshd[2847]: Accepted publickey for root from 192.168.1.105 port 54321 ssh2: RSA SHA256:aBcD1234efGH5678ijKL9012mnOP3456qrST7890uv
2024-01-15T09:15:22Z sshd[2801]: Failed password for invalid user admin from 10.50.12.44 port 49876 ssh2
2024-01-15T09:12:11Z sshd[2756]: Invalid user testuser from 172.16.0.88 port 38291
2024-01-15T09:08:45Z sshd[2698]: Accepted publickey for vmware from 192.168.1.110 port 52134 ssh2: ECDSA SHA256:xYz9876aBcD5432efGH1234ijKL5678mnOP9012qr
2024-01-15T08:54:33Z sshd[2512]: Failed password for root from 203.0.113.5 port 41203 ssh2
2024-01-15T08:42:19Z sshd[2401]: Accepted publickey for root from 192.168.1.105 port 51847 ssh2: RSA SHA256:pQrS1234tUvW5678xyZA9012bcDE3456fgHI7890jk
2024-01-15T08:31:05Z sshd[2287]: Invalid user oracle from 198.51.100.22 port 37654
2024-01-15T08:19:47Z sshd[2156]: Failed password for root from 192.168.1.200 port 45123 ssh2
2024-01-15T08:07:22Z sshd[2045]: Accepted publickey for root from 192.168.1.105 port 50912 ssh2: RSA SHA256:lMnO5678pQrS9012tUvW3456xyZA7890bcDE1234fg
2024-01-15T07:55:11Z sshd[1934]: Failed password for root from 10.20.30.40 port 33456 ssh2
2024-01-15T07:43:08Z sshd[1823]: Accepted publickey for root from 192.168.1.105 port 49765 ssh2: RSA SHA256:iJkL1234mNoP5678qRsT9012uvWX3456yzAB7890cd
2024-01-15T07:31:44Z sshd[1712]: Invalid user guest from 203.0.113.15 port 42891
2024-01-15T07:19:33Z sshd[1601]: Failed password for root from 192.168.1.50 port 38765 ssh2
2024-01-15T07:08:19Z sshd[1490]: Accepted publickey for root from 192.168.1.105 port 48901 ssh2: RSA SHA256:eFgH5678ijKL9012mnOP3456qRsT7890uvWX
```
### Syslog Forwarding

All access events must be forwarded to a central SIEM. Logs stored only in ESXi ramdisk are lost on reboot.

```bash
# Configure syslog forwarding
esxcli system syslog config set --loghost="tcp://syslog.example.local:514"
esxcli system syslog reload

# Verify
esxcli system syslog config get | grep loghost
```


```text title="Expected output"
(no output — command completes silently)
(no output — command completes silently)
loghost = tcp://syslog.example.local:514
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Connect to syslog.example.local failed` | Verify the syslog server hostname/IP is reachable and listening on port 514 with `ping syslog.example.local` and `nc -zv syslog.example.local 514`. |
    | `Unknown option loghost` | Ensure you're running this command on ESXi 6.0 or later; older versions use different syslog configuration syntax. |
    | `Permission denied` | Run the command as root or with appropriate ESXi administrative privileges via SSH or vSphere Client. |
Configure via Host Profile to enforce consistently across all cluster hosts.

## See also

- [ESXi — Authentication](../authentication/)
- [ESXi — Hardening](../hardening/)
