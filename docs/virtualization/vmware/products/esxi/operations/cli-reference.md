---
tags:
  - esxi
  - operations
  - vmware
  - vsphere-8
description: "ESXi CLI Reference reference covering Network, Storage — Devices & Paths, Datastores & VMDK, SAN Connectivity (iSCSI / FC), VM Management (vim-cmd) and 6..."
---
# ESXi CLI Reference

<div class="kb-summary">
ESXi CLI Reference reference covering Network, Storage — Devices & Paths, Datastores & VMDK, SAN Connectivity (iSCSI / FC), VM Management (vim-cmd) and 6 more sections.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>
![ESXi CLI Reference](../../../../../assets/virtualization-vmware-esxi-operations-cli-reference.svg)

ESXi CLI Tool Map

```bash
# Maintenance mode
esxcli system maintenanceMode get
esxcli system maintenanceMode set --enable true
esxcli system maintenanceMode set --enable false

# Via vim-cmd
vim-cmd hostsvc/maintenance_mode_enter
vim-cmd hostsvc/maintenance_mode_exit
```


```text title="Expected output"
Output varies by host and release. See the ESXCLI reference:
https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_system.html
```

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Network

```bash
# Physical NICs
esxcli network nic list
esxcli network nic get -n vmnic0
esxcli network nic stats get -n vmnic0
esxcli network nic up -n vmnic0
esxcli network nic down -n vmnic0

# vSwitches
esxcli network vswitch standard list
esxcli network vswitch standard add -v vSwitch1
esxcli network vswitch standard remove -v vSwitch1
esxcli network vswitch standard uplink add -v vSwitch0 -u vmnic1
esxcli network vswitch standard uplink remove -v vSwitch0 -u vmnic1

# Port groups
esxcli network vswitch standard portgroup list
esxcli network vswitch standard portgroup add -v vSwitch0 -p "VM Network"
esxcli network vswitch standard portgroup remove -v vSwitch0 -p "VM Network"

# VMkernel interfaces
esxcli network ip interface list
esxcli network ip interface ipv4 get
esxcli network ip interface ipv4 set -i vmk0 -I <ip> -N <netmask> -t static
esxcli network ip interface add -i vmk1 -p "vMotion"
esxcli network ip interface remove -i vmk1

# Routing
esxcli network ip route ipv4 list
esxcli network ip route ipv4 add -n 0.0.0.0/0 -g <gateway>
esxcli network ip route ipv4 remove -n 0.0.0.0/0 -g <gateway>

# DNS
esxcli network ip dns server list
esxcli network ip dns server add --server <ip>
esxcli network ip dns server remove --server <ip>
esxcli network ip dns search list

# Connections and neighbors
esxcli network ip connection list
esxcli network ip neighbor list

# esxcfg equivalents
esxcfg-vmknic -l
esxcfg-vswitch -l
esxcfg-nics -l
esxcfg-route
esxcfg-route -a <subnet> <gateway>
```

## Storage — Devices & Paths

```bash
# Devices
esxcli storage core device list
esxcli storage core device list -d <device_id>
esxcli storage core device stats get -d <device_id>

# Paths
esxcli storage core path list
esxcli storage core path list -d <device_id>
esxcli storage core path stats get -p <path_name>

# Adapters
esxcli storage core adapter list
esxcli storage core adapter rescan --adapter vmhba0
esxcli storage core adapter rescan --all

# NMP (Native Multipathing)
esxcli storage nmp device list
esxcli storage nmp path list
esxcli storage nmp satp list
esxcli storage nmp psp list
esxcli storage nmp psp roundrobin deviceconfig set --device <device_id> --type iops --iops 1

# VMFS / filesystems
esxcli storage vmfs extent list
esxcli storage filesystem list
esxcli storage filesystem mount -u <uuid>
esxcli storage filesystem unmount -u <uuid>
esxcli storage filesystem rescan

# Legacy
esxcfg-scsidevs -l
esxcfg-scsidevs -m
```


```text title="Expected output"
Output varies by host and release. See the ESXCLI reference:
https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_storage.html
```
## Datastores & VMDK

```bash
# List all datastores visible to the host
ls /vmfs/volumes/
esxcli storage filesystem list

# List contents of a datastore
ls /vmfs/volumes/<datastore>/
ls -lah /vmfs/volumes/<datastore>/<vm_folder>/

# Disk usage per directory
du -sh /vmfs/volumes/<datastore>/*
du -sh /vmfs/volumes/<datastore>/<vm_folder>/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ls: cannot access '/vmfs/volumes/<datastore>/': No such file or directory` | Replace `<datastore>` with an actual datastore name from the `ls /vmfs/volumes/` output. |

```bash
# vmkfstools — VMDK operations
vmkfstools -l /vmfs/volumes/<ds>/<vm>/<vm>.vmdk
vmkfstools -c 100G -d thin /vmfs/volumes/<ds>/<vm>/<vm>.vmdk
vmkfstools -i source.vmdk dest.vmdk
vmkfstools -X 200G /vmfs/volumes/<ds>/<vm>/<vm>.vmdk
vmkfstools -k /vmfs/volumes/<ds>/<vm>/<vm>.vmdk
vmkfstools -p /vmfs/volumes/<ds>/<vm>/<vm>.vmdk
vmkfstools -e /vmfs/volumes/<ds>/<vm>/<vm>.vmdk

# Datastore info via vim-cmd
vim-cmd hostsvc/datastore/listsummary
vim-cmd hostsvc/datastore/info <datastore_name>
esxcli storage core adapter rescan --all
vim-cmd hostsvc/storage/refresh

# Snapshot delta files
find /vmfs/volumes/<ds>/ -name "*-delta.vmdk" -o -name "*-0000*.vmdk" 2>/dev/null

# VMFS troubleshooting
esxcli storage vmfs extent list
esxcli storage vmfs snapshot list
esxcli storage vmfs snapshot resignature -l <label>
esxcli storage filesystem unmount -l <datastore_label>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Cannot open the disk '/vmfs/volumes/<ds>/<vm>/<vm>.vmdk' : The file is in use` | **Stop.** Find out which VM, host, backup or snapshot task is using the disk. Don't power off a VM or remove a lock just to clear the error. Check with the VM's owner, then use Broadcom's steps for the task. |

## SAN Connectivity (iSCSI / FC)

```bash
# Fibre Channel — HBAs and WWPNs
esxcli storage san fc list
esxcli storage san fc stats get -A vmhba0
esxcli storage san fc stats get -A vmhba1
esxcli storage nmp device list | grep vmhba
esxcli storage nmp path list
esxcli storage nmp path list -d <naa.xxx>
esxcli storage core path list | grep "dead\|Dead"

# iSCSI
esxcli iscsi adapter list
esxcli iscsi adapter get -A vmhba64
esxcli iscsi adapter discovery sendtarget list -A vmhba64
esxcli iscsi adapter discovery sendtarget add \
    --address <iscsi_target_ip>:3260 -A vmhba64
esxcli iscsi adapter discovery sendtarget remove \
    --address <iscsi_target_ip>:3260 -A vmhba64
esxcli iscsi session list
esxcli iscsi logicalnetworkportal list -A vmhba64

# Multipathing
esxcli storage core path list
esxcli storage nmp device list
esxcli storage nmp device list | grep -E "Device:|PSP:"
esxcli storage nmp device set -d <naa.xxx> -P VMW_PSP_RR
esxcli storage core adapter rescan --all
esxcli storage core adapter rescan -A vmhba0

# LUN and device info
esxcli storage core device list
esxcli storage core device list -d <naa.xxx>
esxcli storage core device vaai status get -d <naa.xxx>
esxcli storage core device list | grep "Queue Full Threshold"
esxcli storage core device set --device <naa.xxx> -O MaxQueueDepth=64

# APD / PDL troubleshooting
grep -i "APD\|PDL\|lost path" /var/log/vmkernel.log | tail -20
esxcli storage core path list | grep -A 5 "State: dead"
esxcli storage core adapter rescan --all
esxcli storage core path list | grep -c "State: active"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown option --address` | `--address` is the correct option for `esxcli iscsi adapter discovery sendtarget add`; this error means it was passed to a different subcommand or the namespace is mistyped. Check the syntax for your build with `esxcli iscsi adapter discovery sendtarget add --help`. |

## VM Management (vim-cmd)

```bash
# List all VMs
vim-cmd vmsvc/getallvms

# Power state
vim-cmd vmsvc/power.getstate <vmid>
vim-cmd vmsvc/power.on <vmid>
vim-cmd vmsvc/power.off <vmid>
vim-cmd vmsvc/power.shutdown <vmid>
vim-cmd vmsvc/power.reboot <vmid>
vim-cmd vmsvc/power.suspend <vmid>
vim-cmd vmsvc/power.reset <vmid>

# VM details
vim-cmd vmsvc/get.summary <vmid>
vim-cmd vmsvc/get.config <vmid>
vim-cmd vmsvc/get.guest <vmid>
vim-cmd vmsvc/get.tasklist <vmid>

# Snapshots
vim-cmd vmsvc/snapshot.get <vmid>
vim-cmd vmsvc/snapshot.create <vmid> <name> <description> <memory> <quiesce>
vim-cmd vmsvc/snapshot.removeall <vmid>

# Register / unregister
vim-cmd vmsvc/unregister <vmid>
vim-cmd solo/registervm /vmfs/volumes/<ds>/<vm>/<vm>.vmx

# Host summary
vim-cmd hostsvc/hostsummary
vim-cmd hostsvc/net/info
```

## vSAN Commands

```bash
# Cluster status
esxcli vsan cluster get
esxcli vsan health cluster list
esxcli vsan health cluster list | grep -v -i "green"

# Storage and disk groups
esxcli vsan storage list
esxcli vsan storage list | grep -E "Is SSD|Disk Group"

# Objects and resyncing
esxcli vsan debug object list
esxcli vsan debug object list | awk '/Object UUID:/{u=$NF} /Health:/ && !/Health: healthy/{print u, $0}'  # no output = all healthy
esxcli vsan debug resync list
esxcli vsan debug resync list | grep -E "Total Bytes|Remaining"

# Networking
esxcli vsan network list

# Datastore
esxcli vsan datastore list
esxcli vsan trace get
```


```text title="Expected output"
Output varies by host and release. See the ESXCLI reference:
https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Could not connect to the host. The VSAN service may not be running.` | Check the host services in the ESXi Host Client (Host → Manage → Services) and verify vSAN is licensed and enabled on the cluster. ESXCLI has no `system service` namespace. |

| vSAN Indicator | Meaning |
|---|---|
| Health: GREEN | Check passing |
| Health: YELLOW | Warning — monitor |
| Health: RED | Failure — action required |
| Resync bytes > 0 | Rebuild or repair active — avoid maintenance |
| Object state: absent | Component missing — check disk/host |
| Object state: degraded | Redundancy reduced — replace disk before next failure |

## Performance & Troubleshooting

```bash
# Interactive top
esxtop

# Kill a VM process
esxcli vm process list
esxcli vm process kill --type soft --world-id <id>
esxcli vm process kill --type hard --world-id <id>
esxcli vm process kill --type force --world-id <id>

# Kernel stats
vsish -e get /world/<worldid>/sched/statsSummary
vsish -e ls /vm/
vsish -e ls /net/pNics/

# Check for dropped packets
esxcli network nic stats get -n vmnic0 | grep -i drop

# CPU ready: use esxtop (CPU view); ESXCLI has no 'sched group' command
```


```text title="Expected output"
Output varies by host and release. See the ESXCLI reference:
https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_network.html
```

## Logs

```bash
# Key log files
# /var/log/vmkernel.log  — Storage, network, driver-level events
# /var/log/hostd.log     — Host management agent (API, VM operations)
# /var/log/vpxa.log      — vCenter agent communication
# /var/log/vobd.log      — Hardware/system observation (IPMI, sensors)
# /var/log/esxi.log      — ESXi core syslog
# /var/log/syslog.log    — General system syslog
# /var/log/auth.log      — SSH logins, sudo
# /var/log/fdm.log       — HA agent (Fault Domain Manager)

# Live tailing
tail -f /var/log/vmkernel.log
tail -f /var/log/hostd.log
tail -f /var/log/vpxa.log
tail -f /var/log/fdm.log
tail -f /var/log/vmkernel.log /var/log/hostd.log

# Searching for issues
grep -i "error\|warning\|fail\|fault" /var/log/vmkernel.log | tail -30
grep -i "error" /var/log/hostd.log | tail -20
grep -i "disconnected\|lost connectivity" /var/log/vpxa.log | tail -10
grep -i "lost path\|path down\|APD\|PDL" /var/log/vmkernel.log | tail -20
grep -i "link down\|carrier\|vmnic" /var/log/vmkernel.log | tail -20
grep -i "isolation\|restart\|fdm" /var/log/fdm.log | tail -20

# Collect support bundle
vm-support -w /vmfs/volumes/<datastore>
# The last lines show the full path of the .tgz file

# Remote syslog
esxcli system syslog config get
esxcli system syslog config set --loghost=udp://syslog.example.local:514
esxcli system syslog reload
esxcli system syslog config set --loghost="udp://syslog1.example.local:514,tcp://syslog2.example.local:514"

# Log rotation and persistence
esxcli system syslog config get | grep -E "rotate\|size"
ls /scratch/log/
cat /etc/vmware/locker.conf
```

## Hardware & Health

```bash
# Platform info
esxcli hardware platform get
esxcli hardware clock get

# CPU
esxcli hardware cpu global get
esxcli hardware cpu list

# Memory
esxcli hardware memory get

# PCI devices
esxcli hardware pci list

# IPMI / BMC
esxcli hardware ipmi bmc get
esxcli hardware ipmi fru list
esxcli hardware ipmi sel list

# Sensors (temp, power, fan) via IPMI sensor data records
esxcli hardware ipmi sdr list
```


```text title="Expected output"
Output varies by host and release. See the ESXCLI reference:
https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_hardware.html
```

## Firewall & NTP

```bash
# Firewall status
esxcli network firewall get
esxcli network firewall set --enabled true
esxcli network firewall set --enabled false

# Rulesets
esxcli network firewall ruleset list
esxcli network firewall ruleset set --enabled true --ruleset-id sshServer
esxcli network firewall ruleset set --enabled false --ruleset-id sshServer

# Allowed IPs per ruleset
esxcli network firewall ruleset allowedip list --ruleset-id sshServer
esxcli network firewall ruleset allowedip add --ruleset-id sshServer --ip-address <ip>
esxcli network firewall ruleset allowedip remove --ruleset-id sshServer --ip-address <ip>

# NTP
esxcli system ntp get
esxcli system ntp set --enabled true --server <ntp_server>
esxcli system ntp set --enabled false
ntpq -p
cat /etc/ntp.conf
/etc/init.d/ntpd restart
```

## Certificates & SSH

```bash
# View current certificate
openssl x509 -in /etc/vmware/ssl/rui.crt -noout -dates
openssl x509 -in /etc/vmware/ssl/rui.crt -noout -subject
openssl x509 -in /etc/vmware/ssl/rui.crt -noout -fingerprint

# Regenerate self-signed cert
/sbin/generate-certificates

# List cert files
ls -la /etc/vmware/ssl/

# Enable / disable SSH via vim-cmd
vim-cmd hostsvc/enable_ssh
vim-cmd hostsvc/disable_ssh

# Enable / disable SSH via service
/etc/init.d/SSH start
/etc/init.d/SSH stop

# Enable SSH via esxcli firewall
esxcli network firewall ruleset set --enabled true --ruleset-id sshServer
```

---

## See also

- [ESXi — Procedures](../procedures/)
- [ESXi — Scripts](../scripts/)
- [ESXi — Health Checks](../health-checks/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
