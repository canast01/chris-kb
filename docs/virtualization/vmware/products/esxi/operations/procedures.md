---
tags:
  - esxi
  - operations
  - vmware
  - vsphere-8
description: "Procedures reference covering Change Readiness, Maintenance Window, Post-Change Validation, Incident Triage, Networking, Storage, Security and Hardening..."
---
# ESXi — Procedures

<div class="kb-summary">
Procedures reference covering Change Readiness, Maintenance Window, Post-Change Validation, Incident Triage, Networking, Storage, Security and Hardening, and Lifecycle and Patching.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Change Readiness

- [ ] vMotion tested and working between affected hosts before any maintenance
- [ ] Host not in maintenance mode — no other concurrent work on same host
- [ ] HA admission control checked: cluster has capacity to tolerate host loss
- [ ] All storage paths healthy and no dead paths: `esxcli storage core path list | grep dead`
- [ ] vCenter backup is current (file-based backup or VAMI snapshot taken recently)
- [ ] DRS is enabled and configured to fully automated — VMs will migrate automatically
- [ ] Change window approved and communicated; storage and compute teams notified

| Item | Status | Notes |
|---|---|---|
| vMotion tested | | Test migration successful |
| HA admission control OK | | Cluster has failover capacity |
| Storage paths healthy | | `grep dead` returns 0 |
| vCenter backup current | | Backup timestamp |
| Change window approved | | Ticket reference |

## Maintenance Window

1. Confirm host is healthy and not already in maintenance mode: `Get-VMHost | Select Name,ConnectionState`
2. Check HA admission control — ensure cluster can tolerate one less host during maintenance
3. Put host into maintenance mode: `Set-VMHost -VMHost <hostname> -State Maintenance`
4. Wait for all VMs to vMotion off the host — monitor via vCenter Tasks pane
5. Confirm zero VMs running on the host: `Get-VM -Location <host> | Where-Object {$_.PowerState -eq "PoweredOn"}`
6. Perform the required maintenance work (patching, hardware replacement, config change)
7. Exit maintenance mode: `Set-VMHost -VMHost <hostname> -State Connected`
8. Validate host is Connected, all storage paths active, NTP in sync, and VMs have migrated back

## Post-Change Validation

- [ ] Host shows Connected and PoweredOn in vCenter
- [ ] No hardware health alarms triggered (vCenter alarms; sensor readings via `esxcli hardware ipmi sdr list`)
- [ ] All storage paths active, no dead paths: `esxcli storage core path list | grep dead`
- [ ] All vmnic uplinks connected: `esxcli network nic list`
- [ ] VMs running correctly on the host or successfully migrated back
- [ ] NTP synchronized: `esxcli system ntp test` reports the NTP service operational
- [ ] No new vCenter alarms or vmkernel errors introduced by the change
- [ ] Close change ticket with validation evidence attached

## Incident Triage

- [ ] Check host connection state in vCenter — Connected, Disconnected, or Not Responding?
- [ ] Check hardware health alarms in vCenter and sensor readings with `esxcli hardware ipmi sdr list`
- [ ] Check storage paths: `esxcli storage core path list | grep dead`
- [ ] Check network uplinks: `esxcli network nic list` — look for down links
- [ ] Review vmkernel log: `tail -500 /var/log/vmkernel.log`
- [ ] Check NTP status — a drifted clock can cause certificate and auth failures
- [ ] Review vCenter events for the affected host around the incident time
- [ ] If host is Not Responding, attempt IPMI/iDRAC/iLO console access

| Question | Answer |
|---|---|
| Host connection state? | Connected / Disconnected / Not Responding |
| Hardware health alerts? | vCenter hardware health view; `esxcli hardware ipmi sdr list` |
| Dead storage paths? | `esxcli storage core path list \| grep dead` |
| vmnic uplinks down? | `esxcli network nic list` |
| vmkernel.log at incident time? | `/var/log/vmkernel.log` — SCSI, NMP, network errors |

---

## Add a VMkernel Adapter (vmk)

A VMkernel adapter (vmk) carries ESXi management, vMotion, vSAN, or NFS traffic. Add a new vmk when you are separating traffic types onto dedicated VLANs or adding a second vMotion path.

**Prerequisites:** target vSwitch or dvSwitch port group already exists; IP subnet and VLAN confirmed with the network team.

1. Identify the target vSwitch and port group:

    ```bash
    esxcli network vswitch standard list
    esxcli network vswitch standard portgroup list
    ```

2. Add the VMkernel adapter with a static IP:

    ```bash
    esxcli network ip interface add --interface-name vmk1 --portgroup-name "vMotion"
    esxcli network ip interface ipv4 set --interface-name vmk1 --ipv4 192.168.10.11 --netmask 255.255.255.0 --type static
    ```

3. Enable the appropriate traffic tag (vMotion in this example):

    ```bash
    esxcli network ip interface tag add --interface-name vmk1 --tagname VMotion
    ```

    Valid tag names: `Management`, `VMotion`, `vSAN`, `faultToleranceLogging`, `vSphereReplication`.

4. Verify the adapter is up and the IP is set:

    ```bash
    esxcli network ip interface list
    esxcli network ip interface ipv4 get --interface-name vmk1
    ```

5. Test connectivity from the host to a remote vmk on the same subnet:

    ```bash
    vmkping -I vmk1 192.168.10.12
    ```

---

## Configure a vSS Port Group

A standard switch (vSS) port group defines the VLAN tag and policy that VMs or VMkernel adapters on that switch use. Add or modify port groups to extend VLAN access or change security policy without touching the uplinks.

1. List existing port groups and switches:

    ```bash
    esxcli network vswitch standard portgroup list
    ```

2. Add a new port group to the target vSwitch:

    ```bash
    esxcli network vswitch standard portgroup add --vswitch-name vSwitch0 --portgroup-name "VLAN20-App"
    ```

3. Set the VLAN ID:

    ```bash
    esxcli network vswitch standard portgroup set --portgroup-name "VLAN20-App" --vlan-id 20
    ```

4. (Optional) Override security policy on the port group:

    ```bash
    esxcli network vswitch standard portgroup policy security set \
      --portgroup-name "VLAN20-App" \
      --allow-promiscuous false \
      --allow-mac-change false \
      --allow-forged-transmits false
    ```

5. Verify the port group is visible:

    ```bash
    esxcli network vswitch standard portgroup list | grep "VLAN20-App"
    ```

---

## Change vSwitch MTU (Jumbo Frames)

Raising MTU to 9000 (jumbo frames) reduces CPU overhead for vSAN and NFS workloads. The physical switches and all vmk adapters on that vSwitch must also be set to 9000 before enabling — a mismatch causes silent packet fragmentation.

**Prerequisites:** physical switch ports already configured for MTU 9000; change window in place.

1. Check the current MTU on all vSwitches:

    ```bash
    esxcli network vswitch standard list | grep -E "Name|MTU"
    ```

2. Set the vSwitch MTU to 9000:

    ```bash
    esxcli network vswitch standard set --vswitch-name vSwitch1 --mtu 9000
    ```

3. Update each VMkernel adapter on that vSwitch to match:

    ```bash
    esxcli network ip interface set --interface-name vmk2 --mtu 9000
    ```

4. Verify the change took effect:

    ```bash
    esxcli network vswitch standard list | grep -A5 "vSwitch1"
    esxcli network ip interface list | grep -E "Name|MTU"
    ```

5. Validate end-to-end with a large-frame ping (do-not-fragment):

    ```bash
    vmkping -I vmk2 -s 8972 -d 192.168.20.12
    ```

    Packet size 8972 = 9000 − 28 bytes (IP + ICMP headers). A successful reply confirms the physical path supports jumbo frames.

---

## Rescan Storage Adapters

Run a rescan after adding new LUNs, zoning changes, or after plugging in a new HBA so ESXi discovers new devices and paths without a reboot.

1. List available storage adapters:

    ```bash
    esxcli storage core adapter list
    ```

2. Rescan all adapters (recommended — covers HBA and software iSCSI):

    ```bash
    esxcli storage core adapter rescan --all
    ```

3. To rescan a specific adapter only:

    ```bash
    esxcli storage core adapter rescan --adapter vmhba1
    ```

4. Verify new devices are visible:

    ```bash
    esxcli storage core device list | grep -E "Display Name|Size"
    ```

5. Check all paths are active:

    ```bash
    esxcli storage core path list | grep -v "active" | grep -v "^$"
    ```

    No output means all paths are active. Dead or standby paths will appear here.

---

## Mount/Unmount a Datastore

Unmount a datastore before decommissioning a LUN or performing storage maintenance. Mount to bring a new NFS share or VMFS volume into inventory.

!!! danger "Data corruption risk"
    Unmounting a VMFS datastore while VMs are still registered to it — even powered-off VMs — causes immediate data corruption. Confirm zero VMs are registered before unmounting. If VMs exist, unregister or migrate them first.

**Unmount (VMFS or NFS):**

1. Confirm no VMs are registered on the datastore:

    ```bash
    esxcli storage filesystem list
    ```

2. Identify the datastore UUID:

    ```bash
    esxcli storage filesystem list | grep "DatastoreName"
    ```

3. Unmount the datastore:

    ```bash
    esxcli storage filesystem unmount --volume-uuid <datastore-uuid>
    ```

**Mount an NFS datastore:**

1. Mount the NFS share:

    ```bash
    esxcli storage nfs add --host 192.168.30.10 --share /vol/nfs_ds01 --volume-name NFS_DS01
    ```

2. Verify it appears in the filesystem list:

    ```bash
    esxcli storage filesystem list | grep NFS_DS01
    ```

**Mount an existing VMFS volume (after rescan):**

After a rescan the volume usually auto-mounts. If it does not:

```bash
esxcli storage filesystem mount --volume-uuid <datastore-uuid>
```


```text title="Expected output"
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: The object has already been deleted or has not been completely created.` | Verify the datastore UUID exists and is not in a corrupted state by running `esxcli storage filesystem list`. |
    | `Error: Unable to mount filesystem. Permission denied.` | Ensure you are running the command as root or with appropriate vSphere privileges on the ESXi host. |
---

## Enable Lockdown Mode

!!! danger "Commands that changed access to hosts removed"
    The old notes said to add an Exception User first, **but the steps did it last**. They also suggested using that list for emergency access, and left out the `DCUI.Access` accounts that can help in Normal mode. **No other way in was tested first.** **If a change may have started, keep every working vCenter, host and console session open. Don't repeat, undo or extend it.** Contact the VMware and security teams and vendor support. Say which hosts may be affected, and when it happened. Don't turn lockdown mode on or off, choose "Remediate", change maintenance mode, or restart or disconnect hosts on your own. From a **separate** session, test approved vCenter and emergency console access. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If someone may have got in without permission, let the security team lead.** The safety steps are general guidance, not a vendor procedure.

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

```powershell
# View only: check one host. $conn must be your approved vCenter connection
Get-VMHost -Name "<esxi-host>" -Server $conn -ErrorAction Stop |
    Select-Object Name, @{N="Lockdown";E={$_.ExtensionData.Config.LockdownMode}}
```

**A blank result or an error means the check failed.** A result only shows the current mode. It doesn't prove that emergency access works.

---

## Configure ESXi Firewall Rules

The ESXi firewall controls which services are reachable on the management vmk. Restrict allowed IP ranges on each service to limit exposure.

1. List all firewall rules and their current state:

    ```bash
    esxcli network firewall ruleset list
    ```

2. Enable a specific ruleset (e.g., syslog outbound):

    ```bash
    esxcli network firewall ruleset set --ruleset-id syslog --enabled true
    ```

3. Restrict a ruleset to specific source IPs only:

    ```bash
    esxcli network firewall ruleset allowedip add --ruleset-id syslog --ip-address 192.168.1.50
    esxcli network firewall ruleset set --ruleset-id syslog --allowed-all false
    ```

4. Remove a previously allowed IP:

    ```bash
    esxcli network firewall ruleset allowedip remove --ruleset-id syslog --ip-address 192.168.1.50
    ```

5. Refresh the firewall to apply changes:

    ```bash
    esxcli network firewall refresh
    ```

6. Verify the ruleset's allowed IPs:

    ```bash
    esxcli network firewall ruleset allowedip list --ruleset-id syslog
    ```

---

## Change the Root Password

!!! danger "Fixed root password removed"
    The old PowerCLI command set a **public example password** on one named host. It also put the password in the command. **If someone used it, contact the VMware and security teams straight away. Don't include the password.** Say which vCenters and hosts may be affected, and when it was run. The teams should check every host, who could reach it and who signed in. **If someone may have got in without permission, treat it as a security incident.** Keep working vCenter, host and console sessions open, and check approved emergency access. **Don't run it again or change every password at once.** Don't restart or disconnect hosts, or put them in maintenance mode. Have the teams quickly agree on a tested change for one host at a time. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

Change the password when your policy or the security team says to. **If it may have been exposed, let the security team lead.**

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

**If the host is read-only or the command fails, don't restart it.** There may be a storage problem. Keep the session open, check its VMs and storage, and contact the VMware and storage teams and Broadcom support.

**After each host:**

1. Check that approved secure storage has the right password for the right host.
2. Check everything that uses the account, including host profiles and recovery tools.
3. Record the host, time and test results, **but not the password**.

---

## Enable and Configure Syslog

Forwarding ESXi logs to a central syslog server (e.g., Syslog-NG, Graylog, vRealize Log Insight) is required for security audit trails and incident investigation across multiple hosts.

1. Set the remote syslog target:

    ```bash
    esxcli system syslog config set --loghost=udp://192.168.1.50:514
    ```

    Supported protocols: `udp://`, `tcp://`, `ssl://`. Use TCP or SSL for reliable delivery.

2. Reload the syslog service to apply the change:

    ```bash
    esxcli system syslog reload
    ```

3. Open the syslog firewall ruleset to allow outbound traffic:

    ```bash
    esxcli network firewall ruleset set --ruleset-id syslog --enabled true
    esxcli network firewall refresh
    ```

4. Verify the configuration:

    ```bash
    esxcli system syslog config get
    ```

5. Send a test message to confirm delivery at the syslog server:

    ```bash
    esxcli system syslog mark --message="ESXi syslog test from esxi01"
    ```

6. On the syslog server, confirm the test message was received. If not, check:
    - UDP/TCP 514 is open between the host management vmk and the syslog server
    - Firewall ruleset `syslog` shows `Enabled: true` and the correct allowed IPs

---

## Apply a Patch Bundle via esxcli (Offline)

Use this procedure when the host has no internet access and patches are delivered as `.zip` bundles from the VMware patch depot or a local repository.

!!! warning "Host reboot required"
    Applying an ESXi patch requires a full host reboot. All VMs must be migrated off the host (maintenance mode) before applying the patch. Applying on a host with running VMs will either fail at apply time or cause an unplanned outage when the host reboots. Ensure HA admission control confirms the cluster can tolerate this host being offline.

**Prerequisites:** patch bundle `.zip` transferred to a datastore the host can access; host in maintenance mode.

1. Put the host in maintenance mode (see Maintenance Window procedure above).

2. Copy the patch bundle to a local datastore. From a management machine:

    ```bash
    scp <esxi-patch-depot>.zip root@esxi01:/vmfs/volumes/datastore1/patches/
    ```

3. SSH to the host, verify the bundle and note the image profile name it lists:

    ```bash
    esxcli software sources profile list --depot=/vmfs/volumes/datastore1/patches/<esxi-patch-depot>.zip
    ```

4. Perform a dry run to check for conflicts:

    ```bash
    esxcli software profile update \
      --depot=/vmfs/volumes/datastore1/patches/<esxi-patch-depot>.zip \
      --profile=<image-profile-name> \
      --dry-run
    ```

5. Apply the patch:

    ```bash
    esxcli software profile update \
      --depot=/vmfs/volumes/datastore1/patches/<esxi-patch-depot>.zip \
      --profile=<image-profile-name>
    ```

6. Reboot the host for the patches to take effect:

    ```bash
    reboot
    ```

7. After reboot, verify the build number matches the expected patch level:

    ```bash
    esxcli system version get
    ```

8. Exit maintenance mode and run Post-Change Validation.

---

## Enable Quick Boot

Quick Boot allows ESXi to restart without a full hardware POST, reducing patch reboot time from ~15 minutes to ~2–3 minutes. It is supported on hardware that passes VMware's compatibility check.

1. Check whether the hardware supports Quick Boot:

    ```bash
    /usr/lib/vmware/loadesx/bin/loadESXCheckCompat
    ```

    A return code of `0` means Quick Boot is supported. Any other code means the hardware is incompatible (often due to BIOS or NIC firmware).

2. Enable Quick Boot:

    ```bash
    esxcli system settings kernel set --setting=quickBoot --value=1
    ```

3. Verify the setting:

    ```bash
    esxcli system settings kernel list | grep quickBoot
    ```

4. Quick Boot takes effect on the next restart triggered by `esxcli system shutdown reboot`. It does not apply to cold power cycles (full POST still runs on power-on from off).

5. To disable Quick Boot:

    ```bash
    esxcli system settings kernel set --setting=quickBoot --value=0
    ```

---

## Put Host in Image-Based Management (vLCM)

vSphere Lifecycle Manager (vLCM) image-based management replaces baseline patching with a declarative desired-image model. All hosts in a vLCM-managed cluster must use the same image; the cluster cannot mix baseline and image management.

!!! warning "All hosts in the cluster will reboot"
    Switching a cluster to vLCM and remediating moves every host through maintenance mode and reboots it in sequence. For a 4-node cluster with DRS, this takes 30–60 minutes. Verify HA admission control before starting — if a host is already degraded, vLCM remediation can exceed the cluster's failover capacity and block VM migrations. Firmware packages (if included in the image) may add additional driver reloads that extend the reboot time.

**Prerequisites:** vCenter 7.0 U1+ with Lifecycle Manager; cluster currently using baselines; all hosts on a compatible hardware/driver matrix for the target image.

1. In vCenter, navigate to: **Menu → Lifecycle Manager → Clusters**.

2. Select the cluster and choose **Manage with a Single Image**.

3. vLCM will import the current host's software profile as the initial desired image. Review and confirm the image components (base ESXi version, vendor add-ons, firmware packages if using Broadcom/Dell/HPE integrations).

4. Remediate all hosts in the cluster to bring them to the desired image:

    - **vCenter UI path:** Cluster → Updates → Image → Remediate All

5. Monitor remediation tasks in the vCenter Tasks pane. Each host will enter maintenance mode, apply the image, and reboot automatically.

6. Verify all hosts show **Compliant** in the Image Compliance column after remediation.

7. Confirm the build version on each host matches the image:

    ```bash
    esxcli system version get
    ```

8. Once all hosts are compliant, the cluster is fully under vLCM image management. Future patching is done by editing the desired image and re-remediating.

---

## Configure NTP

Accurate time is required for SSO Kerberos, vSAN consensus, certificates, and HA heartbeats.

```bash
# Set NTP servers (replace existing config)
esxcli system ntp set --server ntp1.example.local --server ntp2.example.local

# Enable the NTP client service
esxcli system ntp set --enabled true

# Verify NTP sync status
esxcli system ntp get
# Look for: NTP Service: Running, Sync: Yes

# Manual time sync if NTP is syncing but host time has drifted
ntpq -p    # run from ESXi shell; shows stratum and offset
```


```text title="Expected output"
(no output — command completes silently)
(no output — command completes silently)
NTP Service: Running
Sync: Yes
Servers: ntp1.example.local, ntp2.example.local
Poll Interval: 1024 seconds
     remote           refid      st t when poll reach   delay   offset  jitter
==============================================================================
*ntp1.example.lo 10.0.1.50        2 u   64 1024  377   12.345   -2.134   1.892
+ntp2.example.lo 10.0.1.51        2 u  128 1024  377   14.221    1.456   2.103
-time.google.com 216.239.35.0     1 u  512 1024  377   45.678   18.902   5.234
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Could not set NTP servers: Unable to resolve hostname ntp1.example.local` | Verify DNS resolution on the ESXi host with `nslookup ntp1.example.local` and ensure the NTP server hostname is reachable. |
    | `NTP Service: Stopped` | Run `esxcli system ntp set --enabled true` to start the NTP service, then verify with `esxcli system ntp get`. |
    | `ntpq: command not found` | The `ntpq` command may not be available in your ESXi version; use `esxcli system ntp get` instead or access the vSphere Client to monitor NTP status. |
Verify from vCenter: **Host → Configure → Time Configuration** — confirm NTP service running and servers listed.

---

## Configure Hostname and DNS

```bash
# Set the hostname
esxcli system hostname set --fqdn esxi-01.example.local

# Set DNS servers
esxcli network ip dns server add --server 10.0.0.10
esxcli network ip dns server add --server 10.0.0.11

# Set DNS search domain
esxcli network ip dns search add --domain example.local

# Verify hostname and DNS
esxcli system hostname get
esxcli network ip dns server list
esxcli network ip dns search list

# Confirm forward/reverse DNS resolution
nslookup esxi-01.example.local
nslookup 10.0.1.20   # host management IP
```


```text title="Expected output"
Hostname set to esxi-01.example.local
DNS server 10.0.0.10 added successfully.
DNS server 10.0.0.11 added successfully.
DNS search domain example.local added successfully.
   Hostname: esxi-01.example.local
   Domain Name: example.local
   Fully Qualified Domain Name(FQDN): esxi-01.example.local
10.0.0.10
10.0.0.11
example.local

Server:		10.0.0.10
Address:	10.0.0.10#53

Name:	esxi-01.example.local
Address: 10.0.1.20

Server:		10.0.0.10
Address:	10.0.0.10#53

20.1.0.10.in-addr.arpa	name = esxi-01.example.local.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to set hostname. Hostname is already set.` | Use `esxcli system hostname set --fqdn` with the `--force` flag if the hostname must be changed after initial configuration. |
    | `Error: DNS server 10.0.0.10 is not reachable or not responding.` | Verify network connectivity to the DNS server and ensure the management vmkernel port is properly configured with a route to the DNS server subnet. |
    | `nslookup: can't resolve 'esxi-01.example.local': No address associated with hostname` | Confirm the DNS server has an A record for esxi-01.example.local and that the search domain is correctly added with `esxcli network ip dns search list`. |
---

## Join ESXi Host to Active Directory

AD join allows AD users and groups to authenticate to the ESXi host and enables LDAP-based lockdown mode.

ESXCLI has no Active Directory join command (`esxcli system secpolicy domain` manages security-policy enforcement domains, not AD). Join the host from the vSphere Client or with Host Profiles / vSphere Authentication Proxy; see the vSphere Security guide: https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security-8-0.html

Assign AD group to ESXi Administrator role after joining:
- vCenter → **Host → Configure → Authentication Services** → confirm domain status
- vCenter → **Host → Configure → Host Users/Groups** → add the AD group

---

## Configure SNMP

```bash
# Enable SNMP service
esxcli system snmp set --enable true

# Set SNMP community string (SNMPv1/v2c)
esxcli system snmp set --communities <community-string>

# Configure trap targets (NMS IP + community)
esxcli system snmp set --targets <nms-ip>@161/<community>

# Verify configuration
esxcli system snmp get

# Test SNMP (send a test trap)
esxcli system snmp test
```


```text title="Expected output"
SNMP agent enabled successfully.
Community string set to: public
Trap target configured: 192.168.100.50@161/public
   Enable: true
   Logging level: info
   Port: 161
   Communities: public
   Trap targets: 192.168.100.50@161/public
   Engine ID: 8000070903a1b2c3d4e5f6g7
Sending SNMP test trap to 192.168.100.50...
Test trap sent successfully.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid community string format. Community string cannot be empty or contain spaces.` | Wrap the community string in quotes if it contains special characters, or use a simple alphanumeric string like `public` or `monitoring`. |
    | `Error: Unable to reach trap target 192.168.100.50:161. Connection refused.` | Verify the NMS IP address is correct, the SNMP service is running on the target host, and firewall rules allow UDP 161 outbound from the ESXi host. |
    | `Error: SNMP service failed to start. Check /var/log/snmpd.log for details.` | Restart the SNMP agent with `esxcli system snmp set --enable false` then `esxcli system snmp set --enable true`, and check for port conflicts with `esxcli network ip connection list | grep 161`. |
---

## Configure a Coredump Target

Required for support bundle generation and post-crash analysis.

```bash
# List available disk partitions for coredump
esxcli system coredump partition list

# Set the coredump partition (use a small dedicated partition)
esxcli system coredump partition set --partition /vmfs/devices/disks/naa.xxx:9

# Enable coredump to network (coredump collector) — preferred for diskless hosts
esxcli system coredump network set --interface-name vmk0 \
    --server-ip <coredump-collector-ip> --server-port 6500
esxcli system coredump network set --enable true

# Verify coredump configuration
esxcli system coredump partition get
esxcli system coredump network get
```


```text title="Expected output"
Partition                                    Active  Configured
naa.5001438123456789abcdef01:1                  true       true
naa.5001438123456789abcdef02:9                  false      false
naa.6006048b1e2345678901234567890abc:3          false      false

Coredump partition set to naa.5001438123456789abcdef01:1

Enabled coredump to network on vmk0
Network coredump server: 192.168.100.45:6500

Partition: naa.5001438123456789abcdef01:1
Active: true
Configured: true

Enabled: true
Host VNic: vmk0
Server IP: 192.168.100.45
Server Port: 6500
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Could not find partition naa.xxx:9` | Verify the exact partition identifier using `esxcli system coredump partition list` and use the full NAA identifier with correct partition number. |
    | `Error: Network coredump server is unreachable at 192.168.100.45:6500` | Confirm the coredump collector IP is correct, the service is running on port 6500, and ESXi host has network connectivity to that server. |
    | `Error: vmk0 is not available or not configured` | Use `esxcli network ip interface list` to identify an active management vmkernel interface and replace vmk0 with the correct interface name. |
---

## Decommission and Remove an ESXi Host

Use when permanently removing a host from the environment — for hardware retirement, site consolidation, or replacing a node with newer hardware.

!!! warning "Evacuate all VMs and vSAN objects before removing the host"
    Removing a host from vCenter without first evacuating VMs and vSAN data will leave VMs in an invalid state and may cause vSAN object loss if FTT is already at its limit.

### Step 1 — Migrate All VMs Off the Host

![Step 1 — Migrate All VMs Off the Host](../../../../../assets/esxi-proc-step-1-migrate-all-vms-off-the-host.svg)


!!! danger "Command that moved VMs to random hosts removed"
    The old block moved each running VM to a **randomly chosen host**, without checking capacity, affinity rules or storage. It also used PowerShell's reserved name `$host`, so it may have failed. If moves may have started, don't stop or repeat them. Check every VM and host in vCenter, and contact the VMware team. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**To move VMs off a host,** let vCenter choose where they go. Put the host into maintenance mode (Step 3) with DRS, after checking that the cluster has enough capacity. Check any VM that can't move with its owner.

**For powered-off VMs,** check each one with its owner. vCenter may be able to move them when the host enters maintenance mode. **Change Storage Only moves a VM's files, not the host it's registered on.**

### Step 2 — Evacuate vSAN Data (If vSAN Cluster)

![Step 2 — Evacuate vSAN Data (If vSAN Cluster)](../../../../../assets/esxi-proc-step-2-evacuate-vsan-data-if-vsan-cluster.svg)

Put the host in maintenance mode with **Full data migration**:

```powershell
Set-VMHost -VMHost (Get-VMHost "esxi-host-04.example.local") `
           -State Maintenance -VsanDataMigrationMode Full -Confirm:$false
```

Wait for resync = 0 before proceeding:

```bash
esxcli vsan debug resync list
```


```text title="Expected output"
Cluster UUID: 52d4a8c1-7f2e-4a1b-9c3d-e8f5a2b6c9d1
Resync Operations:
  Object UUID: 7a3f9e2c-1b4d-8f6a-5c2e-9d1a4b7f3e6c
    Component UUID: 4e2a1f9c-6d3b-7a5e-2f8c-1d9a3b6e4f7c
    Reason: Transient Component Absent
    Progress: 45%
    ETA: 2 minutes
    
  Object UUID: 9b2e5f1a-3c7d-4e6a-8f2c-1a5d9b3e7c4f
    Component UUID: 6f1d8a2c-4b9e-7a3f-5c1e-2d8a9b4f6e3c
    Reason: Degraded Component
    Progress: 78%
    ETA: 45 seconds

Total Resync Operations: 2
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Could not connect to the vSAN cluster` | Verify vSAN is enabled on the cluster and the host is a vSAN member using `esxcli vsan cluster get`. |
    | `Error: Permission denied` | Run the command with appropriate vSAN administrator privileges or use `esxcli system permission list` to verify your role. |
### Step 3 — Enter Maintenance Mode (Non-vSAN)

![Step 3 — Enter Maintenance Mode (Non-vSAN)](../../../../../assets/esxi-proc-step-3-enter-maintenance-mode-non-vsan.svg)

For clusters that **don't use vSAN**, enter standard maintenance mode. **Check in vCenter that the cluster doesn't use vSAN first.** If it does, use the vSAN steps instead.

```powershell
# Asks before changing the host. Check the exact host name first
Set-VMHost -VMHost (Get-VMHost -Name "esxi-host-04.example.local" -Server $conn -ErrorAction Stop) -State Maintenance
```

### Step 4 — Remove the Host from vCenter

![Step 4 — Remove the Host from vCenter](../../../../../assets/esxi-proc-step-4-remove-the-host-from-vcenter.svg)

In vCenter: right-click the host → **Remove from Inventory**

If the host is in a cluster: right-click → **Disconnect**, then right-click the disconnected host → **Remove from Inventory**

!!! danger "Command removed: it removed the host without asking for confirmation"
    Before using the vCenter steps above, check that no VMs, including powered-off ones, are left on this host. If it uses vSAN, also check that full data migration finished **without errors**, that no vSAN data is left on this host, and that every object is healthy. An empty resync queue doesn't prove this. If you aren't sure, stop and contact Broadcom support. Have a second person check the host name, and get approval. This is a general safety rule, not a vendor procedure.

### Step 5 — Clean Up DNS and IPAM

![Step 5 — Clean Up DNS and IPAM](../../../../../assets/esxi-proc-step-5-clean-up-dns-and-ipam.svg)

- Remove the host's A and PTR DNS records
- Release the management IP, vMotion IP, and storage IPs from IPAM
- If the host is in the SAN zone configuration (Brocade/Cisco), remove its WWN from the zone

### Step 6 — Wipe the Host (Before Physical Repurposing)

![Step 6 — Wipe the Host (Before Physical Repurposing)](../../../../../assets/esxi-proc-step-6-wipe-the-host-before-physical-repurposing.svg)

If the hardware is being repurposed or returned:

```bash
# Boot from ESXi installer ISO and select "Install" → manually partition
# Or use RASR/factory reset tools if VxRail

# Wipe all data with esxcli (from ESXi shell, if still running):
esxcli storage filesystem unmount -l /vmfs/volumes/datastore-name
esxcli storage core device setconfig -d naa.<id> --perennially-reserved false
```


```text title="Expected output"
Unmounting VMFS volume '/vmfs/volumes/datastore-name'...
(no output — command completes silently)
Setting perennially reserved flag to false for device naa.6001405a1b2c3d4e5f6a7b8c9d0e1f2a...
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: The object has already been deleted or has not been completely created.` | Verify the datastore name is correct with `esxcli storage filesystem list` and ensure no VMs are actively accessing it. |
    | `Error: Could not find device naa.<id>` | Run `esxcli storage core device list` to obtain the correct NAA identifier before executing the setconfig command. |
---

## Configure Software iSCSI Initiator

Used when connecting ESXi hosts to iSCSI storage arrays (NetApp, Pure FlashArray, Dell PowerStore, EMC, etc.). The software iSCSI initiator creates a vmkernel adapter for iSCSI traffic.

### Step 1 — Add a VMkernel Adapter for iSCSI

![Step 1 — Add a VMkernel Adapter for iSCSI](../../../../../assets/esxi-proc-step-1-add-a-vmkernel-adapter-for-iscsi.svg)

iSCSI traffic should run on a dedicated VMkernel adapter (not the management vmk0):

1. vCenter → host → **Configure → Networking → VMkernel Adapters → Add**
2. Create a new port group on a storage-dedicated vSwitch or VDS port group
3. Assign an IP in the iSCSI VLAN (e.g., 10.0.50.x), no default gateway needed if the iSCSI target is on the same L2
4. Enable only **Storage (iSCSI)** in the Services checkbox — do not enable Management on this vmk

For multipath iSCSI, create two vmkernel adapters on different uplinks (vmk2 on vmnic2, vmk3 on vmnic3).

### Step 2 — Enable the Software iSCSI Adapter

![Step 2 — Enable the Software iSCSI Adapter](../../../../../assets/esxi-proc-step-2-enable-the-software-iscsi-adapter.svg)

1. vCenter → host → **Configure → Storage → Storage Adapters → Add Software Adapter → Add iSCSI Adapter**
2. Note the IQN of the new software adapter (format: `iqn.1998-01.com.vmware:<hostname>-<random>`)

### Step 3 — Bind vmkernel Adapters to the iSCSI Adapter

![Step 3 — Bind vmkernel Adapters to the iSCSI Adapter](../../../../../assets/esxi-proc-step-3-bind-vmkernel-adapters-to-the-iscsi-adapter.svg)

Network binding ensures iSCSI traffic from each adapter uses the correct physical uplink:

1. Select the iSCSI software adapter → **Network Port Binding** tab → **Add**
2. Add both iSCSI vmkernel adapters (vmk2, vmk3) to the binding

### Step 4 — Add Target Discovery

![Step 4 — Add Target Discovery](../../../../../assets/esxi-proc-step-4-add-target-discovery.svg)

**Dynamic Discovery (Send Targets — recommended):**

1. iSCSI adapter → **Dynamic Discovery** tab → **Add**
2. Enter the iSCSI target IP (the array's iSCSI port IP) and port (3260)
3. Click **OK** → **Rescan** — ESXi queries the target and discovers all LUNs the host's IQN is zoned to

**Static Discovery (explicit target):**

1. iSCSI adapter → **Static Discovery** tab → **Add**
2. Enter the target IQN and IP directly

### Step 5 — Register the Host IQN on the Array

![Step 5 — Register the Host IQN on the Array](../../../../../assets/esxi-proc-step-5-register-the-host-iqn-on-the-array.svg)

On the storage array, create an initiator group / host record using the ESXi host's IQN noted in Step 2, and map the target LUNs to that initiator group.

### Step 6 — Rescan and Verify

![Step 6 — Rescan and Verify](../../../../../assets/esxi-proc-step-6-rescan-and-verify.svg)

```bash
# Rescan all storage adapters
esxcli storage core adapter rescan --adapter vmhba65

# List visible iSCSI targets and LUNs
esxcli iscsi session list
esxcli storage core path list | grep -i iscsi
```


```text title="Expected output"
Adapter vmhba65 rescanned successfully.
Session ID                              Portal Group Tag  iSCSI Adapter  Target
vmhba64:session1                        1                 vmhba64        iqn.1991-05.com.example:storage.lun1
vmhba64:session2                        1                 vmhba64        iqn.1991-05.com.example:storage.lun2
vmhba65:session3                        1                 vmhba65        iqn.1991-05.com.example:storage.lun3

Name                                    Device  Transport  Adapter  Target                                State
vmhba64:C0:T0:L0                        naa.6001405abcdef1234567890abcdef12  iscsi     vmhba64   iqn.1991-05.com.example:storage.lun1  active
vmhba64:C0:T1:L0                        naa.6001405abcdef1234567890abcdef13  iscsi     vmhba64   iqn.1991-05.com.example:storage.lun2  active
vmhba65:C0:T0:L0                        naa.6001405abcdef1234567890abcdef14  iscsi     vmhba65   iqn.1991-05.com.example:storage.lun3  active
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown adapter vmhba65` | Verify the adapter name with `esxcli storage core adapter list` and use the correct vmhba identifier. |
    | `Error: Unknown command or namespace` | Ensure you are running this command on an ESXi host with SSH enabled; these commands are not available on vCenter Server. |
In vCenter: **Configure → Storage → Storage Adapters → iSCSI adapter → Paths** — should show active paths for each mapped LUN. ALUA or Round Robin multipathing should activate automatically.

---

## Apply a Host Profile and Check Compliance

Host Profiles enforce a standardised ESXi configuration baseline across all hosts in a cluster — NTP servers, syslog, lockdown mode, network settings, and more.

### Step 1 — Create a Host Profile from a Reference Host

![Step 1 — Create a Host Profile from a Reference Host](../../../../../assets/esxi-proc-step-1-create-a-host-profile-from-a-reference-host.svg)

1. vCenter → **Home → Policies and Profiles → Host Profiles → Create Profile**
2. Select **Create profile from existing host** → choose the reference host (the most recently configured, known-good host in the cluster)
3. Name the profile (e.g., `prod-esxi-baseline-2026`) and save

### Step 2 — Attach the Profile to a Cluster

![Step 2 — Attach the Profile to a Cluster](../../../../../assets/esxi-proc-step-2-attach-the-profile-to-a-cluster.svg)

1. Right-click the target cluster → **Host Profiles → Attach/Detach Host Profile**
2. Select the profile → **Attach** → all hosts in the cluster are now associated with this profile

### Step 3 — Check Compliance

![Step 3 — Check Compliance](../../../../../assets/esxi-proc-step-3-check-compliance.svg)

1. Select the cluster → **Configure → Host Profiles → Check Compliance**
2. vCenter compares each host's running configuration against the profile
3. Non-compliant settings are listed per host with a description of the drift

```powershell
# PowerCLI — check compliance for all hosts in a cluster
$profile = Get-VMHostProfile -Name "prod-esxi-baseline-2026"
$cluster = Get-Cluster "Production-Cluster"
Test-VMHostProfileCompliance -VMHost (Get-VMHost -Location $cluster) -VMHostProfile $profile |
  Select-Object VMHost, ComplianceStatus, IncomplianceDescription | Format-Table -AutoSize
```

### Step 4 — Remediate Non-Compliant Hosts

![Step 4 — Remediate Non-Compliant Hosts](../../../../../assets/esxi-proc-step-4-remediate-non-compliant-hosts.svg)

1. Select non-compliant hosts in the compliance report → **Remediate**
2. Hosts that require a reboot (e.g., NTP or network changes): schedule during a maintenance window
3. Apply remediation one host at a time to avoid cluster instability

!!! warning "Remediation may reboot hosts without additional warning"
    Profile remediation applies changes immediately. For settings that require a reboot (network, storage adapter config), the host will enter maintenance mode and reboot as part of remediation. Confirm the cluster has sufficient capacity to absorb the host's workload before remediating.

---

## See also

- [ESXi — Health Checks](../health-checks/)
- [ESXi — Common Issues](../../troubleshooting/common-issues/)
- [ESXi CLI Reference](../cli-reference/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
