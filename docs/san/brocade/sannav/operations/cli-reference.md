---
tags:
  - operations
  - san
---
# Brocade SANnav — CLI Reference

*Applies to: Brocade FOS 9.x*
![Brocade SANnav — CLI Reference](../../../../assets/san-brocade-sannav-operations-cli-reference.svg)

```bash
# SANnav 3.0.x: log in as sannavmgr and use the sannavcc menu
# (it can start, stop, restart, restore and show the status of SANnav)
cd <install_home>/bin
./sannavcc
```

```text title="Expected output"
Output varies. See: https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-installation-and-migration/3-0-1x/managing-the-sannav-server---sannav-command-center.html
```

```bash
# Show current IP configuration
ip addr show eth0

# Show hostname
hostname

# Show DNS configuration
cat /etc/resolv.conf

# Test connectivity to a managed switch
nc -zv <switch-ip> 443
# If it fails, check the network, the firewall and HTTPS on the switch

# Test LDAP connectivity
ldapsearch -H ldaps://ldap.corp.example.com \
  -D "CN=sannav-svc,OU=Service Accounts,DC=corp,DC=example,DC=com" \
  -w <password> -b "DC=corp,DC=example,DC=com" "(sAMAccountName=testuser)"
```

```bash
# Main application log
tail -f /opt/sannav/logs/server.log

# Discovery engine log
tail -f /opt/sannav/logs/discovery.log

# Event processing log
tail -f /opt/sannav/logs/event-engine.log

# Upgrade log
cat /opt/sannav/logs/upgrade.log

# Search logs for errors in the last 100 lines
grep -i "ERROR\|FATAL\|Exception" /opt/sannav/logs/server.log | tail -100

# Show system journal (OS-level)
journalctl -u sannav -n 100 --no-pager
```

```bash
# Disk usage
df -h

# Check SANnav data directory size
du -sh /opt/sannav/data/

# Check database sizes individually
du -sh /opt/sannav/data/postgres/
du -sh /opt/sannav/data/influxdb/

# Memory usage
free -h

# CPU load
uptime
```

Use `sannav_api.py` from the [Scripts](../scripts/) page. It logs in, checks certificates and logs out. The API addresses start with `/external-api/v1/`. See Broadcom's [API list](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-rest-api/3-0-1x/Resources-REST-API.html).

| Information | SANnav 3.0.1 API call |
|---|---|
| Fabrics | `GET /external-api/v1/discovery/fabrics/` |
| Switches | `GET /external-api/v1/inventory/switches/` |
| Ports | `GET /external-api/v1/inventory/switchports/` |

Switch and port lists can come in pages. Keep going while `numOfEntitiesNotReturned` is above 0.

For events and alerts, use the Fault Module calls in Broadcom's [API list](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-rest-api/3-0-1x/Resources-REST-API.html).

| Task | API call |
|---|---|
| Create a zoning snapshot (SANnav 2.4.0+, Fabric OS 9.0.0+) | `POST /external-api/v1/zoning/snapshots` |
| List a fabric's snapshots (SANnav 3.0.1+) | `GET /external-api/v1/zoning/snapshots?fabricName=<name>` |

Snapshots stay in SANnav. To see the zoning on a switch, use `cfgshow` and `cfgactvshow`.

The API returns JSON, not CSV. To make a CSV, start from `sannav-offline-ports.py` on the [Scripts](../scripts/) page.

Upgrade firmware with **FOS Version Management** in SANnav, and follow Broadcom's [Firmware Management guide](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal/3-0-1x/v24521913/v26343470.html). Check the supported path, upgrade one fabric at a time, and check that hosts have working paths through the other one first.

To find ports that aren't online, use `sannav-offline-ports.py` on the [Scripts](../scripts/) page. It reads every page, so it doesn't miss any.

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

- [Sannav — Procedures](../procedures/)
- [Sannav — Scripts](../scripts/)
- [Sannav — Health Checks](../health-checks/)
