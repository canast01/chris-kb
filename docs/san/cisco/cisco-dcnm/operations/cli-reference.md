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

```bash
# Test SSH connectivity to a managed switch
ssh -o ConnectTimeout=5 -o BatchMode=yes dcnm_mgmt@<switch-ip> 'show version' 2>&1

# Test SNMP v3 connectivity to a switch
snmpget -v3 -u dcnm_poll -l authPriv -a SHA -A <auth-pass> \
  -x AES -X <priv-pass> <switch-ip> sysDescr.0

# Test if DCNM is receiving traps (capture for 30 seconds)
sudo tcpdump -i eth0 -n udp port 162 -c 20
```

```bash
# Check HA status
/usr/local/cisco/dcm/dcnm/bin/dcnm-ha-status.sh

# Initiate manual failover (from active node — forces standby to become active)
/usr/local/cisco/dcm/dcnm/bin/dcnm-ha-failover.sh

# Check VIP status
ip addr show | grep <vip-address>
```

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
