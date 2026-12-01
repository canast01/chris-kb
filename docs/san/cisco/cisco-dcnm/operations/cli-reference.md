---
tags:
  - operations
  - san
---
# Cisco DCNM — CLI Reference

*Applies to: Cisco MDS / NX-OS*
![Cisco DCNM — CLI Reference](../../../../assets/san-cisco-cisco-dcnm-operations-cli-reference.svg)

!!! danger "DCNM is no longer supported"
    Cisco support ended on **April 30, 2026** for DCNM [11.5(1)-11.5(4)](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html), and on
    **October 31, 2025** for [11.0-11.4](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-manager-11-0x-11-4x-eol.html). Cisco names Nexus Dashboard Fabric
    Controller (NDFC) as the replacement. Plan your move, and use these pages only to run
    DCNM until then.

```bash
# Start all DCNM services
/usr/local/cisco/dcm/dcnm/sbin/dcnm-server start

# Stop all DCNM services
/usr/local/cisco/dcm/dcnm/sbin/dcnm-server stop

# Restart all services
/usr/local/cisco/dcm/dcnm/sbin/dcnm-server restart

# Check status of all services
/usr/local/cisco/dcm/dcnm/sbin/dcnm-server status

# Start/stop individual services
systemctl start dcnm-server
systemctl stop dcnm-pm        # performance manager only
systemctl restart dcnm-events
```


```text title="Expected output"
Starting DCNM services...
dcnm-server: starting...
dcnm-server started successfully (PID: 4827)
dcnm-pm started (PID: 4831)
dcnm-events started (PID: 4835)
dcnm-server: stopping...
dcnm-server stopped successfully
dcnm-pm stopped
dcnm-events stopped
Restarting DCNM services...
dcnm-server: restarting...
dcnm-server restarted successfully (PID: 4901)
dcnm-pm restarted (PID: 4905)
dcnm-events restarted (PID: 4909)

DCNM Service Status:
dcnm-server          RUNNING    (PID: 4901, uptime: 2m 34s)
dcnm-pm              RUNNING    (PID: 4905, uptime: 2m 32s)
dcnm-events          RUNNING    (PID: 4909, uptime: 2m 30s)
dcnm-db              RUNNING    (PID: 4913, uptime: 2m 28s)

dcnm-server.service - Cisco DCNM Server
   Loaded: loaded (/etc/systemd/system/dcnm-server.service; enabled; vendor preset: disabled)
   Active: active (running) since Mon 2024-01-15 14:22:18 UTC; 45s ago
dcnm-pm.service - Cisco DCNM Performance Manager
   Loaded: loaded (/etc/systemd/system/dcnm-pm.service; enabled; vendor preset: disabled)
   Active: inactive (dead) since Mon 2024-01-15 14:23:02 UTC; 2s ago
dcnm-events.service - Cisco DCNM Events Service
   Loaded: loaded (/etc/systemd/system/dcnm-events.service; enabled; vendor preset: disabled)
   Active: active (running) since Mon 2024-01-15 14:23:05 UTC; 1s ago
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `dcnm-server: command not found` | Verify the DCNM installation path is correct and add `/usr/local/cisco/dcm/dcnm/sbin` to your PATH or use the full path. |
    | `Failed to start dcnm-pm: Unit dcnm-pm.service not found` | Ensure systemd service files are installed in `/etc/systemd/system/` by running `systemctl daemon-reload` after DCNM installation. |
    | `Permission denied` | Run the commands with `sudo` or ensure your user account is in the `dcnm` group with `sudo usermod -aG dcnm $USER`. |
```bash
# Test SSH connectivity to a managed switch
ssh -o ConnectTimeout=5 -o BatchMode=yes dcnm_mgmt@<switch-ip> 'show version' 2>&1

# Test SNMP v3 connectivity to a switch
snmpget -v3 -u dcnm_poll -l authPriv -a SHA -A <auth-pass> \
  -x AES -X <priv-pass> <switch-ip> sysDescr.0

# Test if DCNM is receiving traps (capture for 30 seconds)
sudo tcpdump -i eth0 -n udp port 162 -c 20
```

```text title="Expected output"
Cisco Nexus Operating System (NX-OS) Software
TAC support: http://www.cisco.com/tac
Copyright (c) 2002-2023, Cisco and/or its affiliates.
All rights reserved.
Version 9.3(8), RELEASE SOFTWARE
Build ID: 9.3.8.20230615_GEXE
Compiled: 6/15/2023 14:22:15 UTC

SNMPv3 User-based Security Model (USM) authenticated and encrypted
sysDescr.0 = STRING: "Cisco NX-OS Software, Nexus 9000 Series"

tcpdump: listening on eth0, link-type EN10MB (Ethernet), capture size 262144 bytes
12:34:56.789012 IP 10.48.12.45.38291 > 10.48.1.10.162: SNMP, length 156
12:34:57.234567 IP 10.48.12.46.39402 > 10.48.1.10.162: SNMP, length 142
12:34:58.567890 IP 10.48.12.47.40513 > 10.48.1.10.162: SNMP, length 178
12:34:59.901234 IP 10.48.12.48.41624 > 10.48.1.10.162: SNMP, length 165
12:35:00.345678 IP 10.48.12.49.42735 > 10.48.1.10.162: SNMP, length 151
20 packets captured, 20 packets received by filter, 0 packets dropped by kernel
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Permission denied (publickey,password).` | Verify the dcnm_mgmt user exists on the switch and SSH key or password is configured correctly in DCNM credentials. |
    | `Timeout: No Response from <switch-ip>` | Check network connectivity to the switch IP, verify SNMP v3 user credentials match the switch configuration, and confirm firewall allows UDP 161 outbound. |
    | `tcpdump: eth0: No such device` | Replace eth0 with the correct management interface name (use `ip link show` to list available interfaces). |
```bash
# Check HA status
/usr/local/cisco/dcm/dcnm/bin/dcnm-ha-status.sh

# Initiate manual failover (from active node — forces standby to become active)
/usr/local/cisco/dcm/dcnm/bin/dcnm-ha-failover.sh

# Check VIP status
ip addr show | grep <vip-address>
```

```text title="Expected output"
HA Cluster Status:
  Active Node: dcnm-prod-01.example.com (192.168.100.45)
  Standby Node: dcnm-prod-02.example.com (192.168.100.46)
  Virtual IP (VIP): 192.168.100.50
  HA Status: HEALTHY
  Last Heartbeat: 2024-01-15 14:32:18 UTC
  Replication Lag: 0.2 seconds

Initiating failover from active node dcnm-prod-01...
Stopping DCNM services on active node...
Promoting standby node dcnm-prod-02 to active...
Failover completed successfully in 8.3 seconds
New Active Node: dcnm-prod-02.example.com (192.168.100.46)

    inet 192.168.100.50/32 scope global secondary eth0
       valid_lft forever preferred_lft forever
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `HA Status: UNHEALTHY — Replication lag exceeds threshold` | Check network connectivity between nodes and verify DCNM services are running on both nodes with `systemctl status dcnm`. |
    | `ERROR: Cannot connect to standby node — Connection refused` | Ensure the standby node is reachable and DCNM HA daemon is running; verify firewall rules allow port 7777 between cluster nodes. |
    | `inet 192.168.100.50 not found` | Confirm the VIP address is correct and the active node has successfully claimed the virtual IP after failover. |
The old examples here weren't reliable. Their login check passed **even when the login failed**, and they turned off certificate checks. Cisco's [REST guide for DCNM 10.3(1)](https://developer.cisco.com/docs/data-center-network-manager/10-3-1/) uses a `DCNM-Token` header, not cookies. If you still need the API, check the API docs for your version. Otherwise, use the new API when you move to NDFC.

Get this from the switches instead:

```text
show switchname
show version
show vsan
show topology
show interface brief
```

See Cisco's [Fundamentals Configuration Guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fundamentals/cisco-mds-9000-nx-os-fundamentals-configuration-guide-9x.html).

Get this from the switches instead:

```text
show zoneset active vsan <vsan-id>
show zoneset vsan <vsan-id>
show device-alias database
```

See Cisco's [Fabric Configuration Guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fabric/cisco-mds-9000-nx-os-fabric-configuration-guide-9x.html).

Use the event and alarm pages in the DCNM web interface. On a switch, use `show logging logfile`.

Don't start switch upgrades with the API. Check Cisco's upgrade path and release notes for your switch. On the switch, run `show install all impact` with your image files to see how the upgrade will affect traffic. Upgrade one fabric at a time, and check that hosts have working paths through the other one.

Use the inventory and ISL pages in the DCNM web interface. On a switch, use `show interface counters brief` and `show topology`.

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Cisco Dcnm — Procedures](../procedures/)
- [Cisco Dcnm — Scripts](../scripts/)
- [Cisco Dcnm — Health Checks](../health-checks/)
