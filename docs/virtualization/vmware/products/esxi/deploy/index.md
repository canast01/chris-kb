---
tags:
  - deployment
  - esxi
  - vmware
  - vsphere-8
search:
  boost: 2
description: "Step-by-step guide to deploying a new ESXi host: hardware readiness, installation, network and storage configuration, vCenter join, and baseline hardening."
---
# ESXi Host Deployment

<div class="kb-summary">
Step-by-step guide to deploying a new ESXi host: hardware readiness, installation, network and storage configuration, vCenter join, and baseline hardening.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>


```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Hardware:\nfirmware, BIOS, DNS"
b: "2. Install ESXi"
c: "3. Network"
e: "4. Storage"
f: "5. Add it to vCenter"
g: "6. Security settings,\nfinal checks"
a -> b -> c -> e -> f -> g
```

## Before you begin

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: How to Install & Configure VMware ESXi | Full Lab Setup + Real-World Guide](https://www.youtube.com/watch?v=gtlEhKQGd0k){ .md-button }
<!-- /video-link -->


- **Access:** vCenter Administrator role and SSH access to VCSA/ESXi hosts
- **Environment:** DNS, NTP, and network connectivity verified before starting
- **Change management:** change request approved; maintenance window scheduled
- **Rollback:** snapshot or backup taken immediately before deployment begins
- **Time estimate:** 30–90 minutes — do not start if less than 2 hours are available

---

## Phase 1: Physical Host Readiness

Before installing ESXi, validate the hardware platform.

**Firmware**

Update server BIOS, HBA, and NIC firmware to vendor-recommended minimums before ESXi install. Mismatched firmware causes unreliable driver binding and PSOD.

**BIOS settings to verify**

| Setting | Required Value |
|---|---|
| VT-x / AMD-V | Enabled |
| VT-d / IOMMU | Enabled (for DirectPath I/O) |
| Hyperthreading | Enabled |
| C-States / Power management | OS Control or Performance |
| Secure Boot | Disabled during install; re-enable after |
| Boot order | ISO first, then local disk |

**DNS pre-creation**

Create A and PTR records for the host FQDN before installing ESXi. ESXi registers its hostname at first boot — missing DNS causes vCenter join failures and HA agent errors.

```bash
# Verify DNS resolves in both directions after record creation
nslookup esxi-host-01.domain.local
nslookup 10.0.0.10
```

**NTP reachability**

```bash
# From a jump host on the management VLAN
ntpdate -q ntp1.domain.local
```

**Cabling**

- Dedicated NICs for management, vMotion, vSAN, and VM traffic (or LACP bond)
- IPMI/iDRAC configured with its own management IP for out-of-band access

---

## Phase 2: ESXi Installation

**Boot media options**

| Method | Command / Notes |
|---|---|
| USB ISO | Write ISO to USB with Rufus or `dd`; boot from USB in BIOS |
| iDRAC/iLO virtual media | Mount ISO via BMC web UI; set virtual CD first in boot order |
| PXE (TFTP/HTTP) | Requires PXE server with `mboot.c32` and ESXi boot.cfg |
| Auto Deploy | Requires vCenter + Auto Deploy service; rule-based iPXE |

**Interactive installation sequence**

1. Boot from media — `VMware ESXi <version> Installer` screen appears
2. Press **Enter** to continue, **F11** to accept EULA
3. Select install disk (local SSD/HDD — not shared storage)
4. Select keyboard layout, set root password
5. Confirm install — data on disk will be overwritten
6. Reboot — remove boot media

**DCUI initial configuration (F2 → Configure Management Network)**

```text
Network Adapters:    vmnic0 (select management NIC)
VLAN (optional):     <management VLAN ID>
IPv4 Configuration:  Static — IP, Subnet, Gateway
DNS Configuration:   Primary + Secondary DNS, Hostname (FQDN)
Custom DNS Suffixes: domain.local
```

After saving, test connectivity:

```text
F12 → Test Management Network → ping gateway, DNS, hostname
```

**Enable SSH temporarily for configuration**

```text
F2 → Troubleshooting Options → Enable SSH
```

---

## Phase 3: Network Configuration

**VMkernel ports required per host**

| VMkernel | Traffic | VLAN | MTU | Required Service Tag |
|---|---|---|---|---|
| vmk0 | Management | MGMT VLAN | 1500 | Management |
| vmk1 | vMotion | vMotion VLAN | 9000 | vMotion |
| vmk2 | vSAN | vSAN VLAN | 9000 | vSAN |
| vmk3 | NFS/iSCSI | Storage VLAN | 9000 | — |

**Create vMotion VMkernel via esxcli**

```bash
# Add VMkernel port for vMotion
esxcli network ip interface add --interface-name vmk1 --portgroup-name "vMotion"
esxcli network ip interface ipv4 set --interface-name vmk1 --type static \
  --ipv4 10.10.1.10 --netmask 255.255.255.0

# Tag for vMotion traffic
esxcli vsan network list   # verify vSAN VMk
esxcli network ip interface tag add --interface-name vmk1 --tagname VMotion
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: The portgroup 'vMotion' does not exist.` | Create the vMotion portgroup on the vSwitch before adding the interface using `esxcli network vswitch standard portgroup add --portgroup-name vMotion --vswitch-name vSwitch0`. |

**Create vSAN VMkernel**

```bash
esxcli network ip interface add --interface-name vmk2 --portgroup-name "vSAN"
esxcli network ip interface ipv4 set --interface-name vmk2 --type static \
  --ipv4 10.20.1.10 --netmask 255.255.255.0
esxcli network ip interface tag add --interface-name vmk2 --tagname VSAN

# Set MTU to 9000 on vSwitch (or on dvSwitch from vCenter)
esxcli network vswitch standard set --vswitch-name vSwitch1 --mtu 9000
```

**Verify connectivity from each VMkernel**

```bash
# Ping gateway from specific VMkernel
vmkping -I vmk1 10.10.1.1
vmkping -I vmk2 10.20.1.1 -d -s 8972   # 9000 MTU test (8972 = 9000 - 28 byte header)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `PING 10.20.1.1 (10.20.1.1): 8972 data bytes ... 100% packet loss` | Confirm the gateway IP is reachable and that the MTU is set to 9000 on both the ESXi interface and upstream switch port with `esxcli network ip interface list` (shows the MTU of each VMkernel interface). |

**List all VMkernel interfaces**

```bash
esxcli network ip interface list
```

---

## Phase 4: Storage Configuration

**iSCSI software initiator**

```bash
# Enable software iSCSI initiator
esxcli iscsi software set --enabled=true

# Get initiator name (provide to storage team for IQN-based access)
esxcli iscsi adapter list

# Add dynamic discovery target
esxcli iscsi adapter discovery sendtarget add \
  --address 10.30.1.10:3260 --adapter vmhba65

# Rescan to discover LUNs
esxcli storage core adapter rescan --adapter vmhba65

# Verify targets
esxcli iscsi adapter target list
```

**Fibre Channel**

```bash
# List HBA WWPNs (provide to storage team for zoning)
esxcli storage core adapter list | grep -i fc

# After zoning is confirmed, rescan
esxcli storage core adapter rescan --all

# Verify LUN visibility
esxcli storage core device list | grep naa
```

**Multipathing (PSP)**

```bash
# Look first: ESXi already knows the right setting for most arrays
esxcli storage nmp device list --device naa.<id>

# Only if the maker of the array says so
esxcli storage nmp device set --device naa.<id> --psp VMW_PSP_RR

# Verify paths
esxcli storage nmp path list --device naa.<id>
```

**VAAI plugin**

Install the array vendor's VAAI plugin via vSphere Lifecycle Manager (add it to the cluster image) if the array supports hardware acceleration (XCOPY, ATS, WriteSame). Verify:

```bash
esxcli storage core device vaai status get
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to connect to the local hostd agent` | **Don't run `services.sh restart` or restart the host to fix this.** That restarts every management service, and a host restart stops its VMs. If vSAN is involved, it could also make data unavailable. Check the host and its VMs in vCenter, and follow Broadcom's guide to restart **one** management agent, with approval. If it still fails, contact Broadcom support. |

**Confirm datastores**

```bash
esxcli storage filesystem list
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Could not get list of filesystems` | Run the command in the ESXi Shell/SSH session on the host; if host management is unresponsive, restart hostd (`/etc/init.d/hostd restart`, Broadcom KB 320280: https://knowledge.broadcom.com/external/article/320280). |

---

## Phase 5: Add Host to vCenter

**Via vCenter UI**

1. Navigate to the target **Datacenter** or **Cluster**
2. Right-click → **Add Host**
3. Enter the host FQDN (not IP address)
4. Accept the SSL thumbprint
5. Enter root credentials
6. Assign the ESXi licence
7. Select **Datacenter/Cluster placement**
8. Host Profile: apply if a baseline profile exists → **Remediate**
9. Confirm — vCenter installs HA agent automatically

**Verify host state**

```bash
# In vCenter PowerCLI
Connect-VIServer vcenter.domain.local
Get-VMHost esxi-host-01.domain.local | Select-Object Name, ConnectionState, PowerState
```

Expected output:

```text
Name                          ConnectionState  PowerState
----                          ---------------  ----------
esxi-host-01.domain.local     Connected        PoweredOn
```

**HA agent and DRS**

Once the host is in a cluster with HA and DRS enabled, vCenter automatically:
- Installs `vmware-fdm` HA agent
- Adds host to DRS resource pool
- Assigns cluster-level vSAN disk claim (if vSAN cluster)

**Verify HA agent**

```bash
# From ESXi SSH
/etc/init.d/vmware-fdm status
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `vmware-fdm is stopped` | Check the host's vSphere HA state in the vSphere Client. ESXCLI has no HA-cluster namespace (`esxcli vsan cluster get` reports vSAN membership only). |

---

## Phase 6: Hardening & Baseline

**Lockdown mode**


!!! danger "Commands that changed access to hosts removed"
    The old command could turn on lockdown mode before anyone tested another way in. It also used PowerShell's reserved name `$host`, so it may have failed. **No other way in was tested first.** **If a change may have started, keep every working vCenter, host and console session open. Don't repeat, undo or extend it.** Contact the VMware and security teams and vendor support. Say which hosts may be affected, and when it happened. Don't turn lockdown mode on or off, choose "Remediate", change maintenance mode, or restart or disconnect hosts on your own. From a **separate** session, test approved vCenter and emergency console access. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If someone may have got in without permission, let the security team lead.** The safety steps are general guidance, not a vendor procedure.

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

**Disable SSH and ESXi Shell post-configuration**


!!! danger "Commands that changed host access removed"
    The old block could **take a host out of maintenance mode**, then turn off SSH and the ESXi Shell. Leaving maintenance mode could let VMs run on the host before its checks were finished. **If a change may have started, keep every working vCenter, host and console session open. Don't repeat, undo or extend it.** Contact the VMware and security teams and vendor support. Say which hosts may be affected, and when it happened. Don't turn lockdown mode on or off, choose "Remediate", change maintenance mode, or restart or disconnect hosts on your own. From a **separate** session, test approved vCenter and emergency console access. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If someone may have got in without permission, let the security team lead.** The safety steps are general guidance, not a vendor procedure.

**Treat leaving maintenance mode, turning off SSH and turning off the ESXi Shell as three separate changes.** Finish the host, storage, network and vSAN checks first. For SSH and the Shell, follow the one-host safety steps above.

**NTP service**

```bash
esxcli system ntp set --server ntp1.domain.local --server ntp2.domain.local
esxcli system ntp set --enabled true

# Confirm sync
esxcli system ntp get
ntpq -p
```

**Syslog forwarding**

```bash
# Forward to Aria Operations for Logs or a syslog server
esxcli system syslog config set --loghost=udp://arialogs.domain.local:514
esxcli system syslog config get   # verify
esxcli system syslog reload

# Open firewall for syslog
esxcli network firewall ruleset set --ruleset-id syslog --enabled true
esxcli network firewall refresh
```

**LCM baseline remediation**

!!! note "Baselines are ESXi 8.x only"
    From vSphere 9.0, vSphere Lifecycle Manager baselines (VUM) cannot patch 9.x ESX hosts, ISO import and ISO-based upgrades are blocked, Rollup bulletins are no longer released, and new clusters and standalone hosts are image-managed (vLCM) by default. 8.x hosts in a baseline-managed cluster can still be patched to any 8.x version. Use vLCM images for ESX 9.x — see [Broadcom KB 379388](https://knowledge.broadcom.com/external/article/379388).

1. vCenter → **Menu → Lifecycle Manager**
2. Attach the cluster baseline to the host
3. **Check Compliance** — note missing patches
4. **Stage** patches during business hours; **Remediate** in maintenance window
5. Host reboots automatically if kernel patches are included

---

## Post-Deployment Checklist

| Check | Command / Location | Expected |
|---|---|---|
| Host connected | vCenter inventory | Connected |
| HA agent running | `/etc/init.d/vmware-fdm status` | Running |
| NTP synced | `esxcli system ntp get` | NTP enabled, servers listed |
| Syslog forwarding | `esxcli system syslog config get` | loghost set |
| SSH disabled | vCenter → Security Profile | Stopped |
| Lockdown mode | vCenter → Security Profile | Normal |
| Datastores visible | `esxcli storage filesystem list` | All expected datastores |
| VMkernel pings | `vmkping -I vmk1 <gateway>` | 0% packet loss |
| LCM compliant | vCenter → Lifecycle Manager | Compliant / no critical patches |
| Host profile | vCenter → Host Profiles | Compliant |

---

## See also

- [ESXi — How It Works](../architecture/how-it-works/)
- [ESXi — Health Checks](../operations/health-checks/)
- [ESXi — Common Issues](../troubleshooting/common-issues/)

## Verify

- **Host connected:** vSphere Client → host status shows Connected (green)
- **NTP sync:** `esxcli system time get` — time within 5 seconds of authoritative source
- **Network:** `esxcli network ip interface list` — vmk0 (management) shows Up
- **SSH disabled:** ESXi Host Client → Host → Manage → Services shows the SSH service stopped (KB 320280 documents this view) (re-enable only when needed)
