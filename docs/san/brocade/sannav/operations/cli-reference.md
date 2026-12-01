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

```text title="Expected output"
1: lo    inet 127.0.0.1/8 scope host lo
1: lo    inet6 ::1/128 scope host lo
2: eth0  inet 192.168.10.45/24 brd 192.168.10.255 scope global eth0
2: eth0  inet6 fe80::250:56ff:fe9a:b1c2/64 scope link

sannav-mgmt-01.corp.example.com

nameserver 192.168.1.10
nameserver 192.168.1.11
search corp.example.com

200

# search result
search: 2
result: 0 Success

dn: CN=testuser,OU=Users,DC=corp,DC=example,DC=com
objectClass: person
objectClass: organizationalPerson
objectClass: user
sAMAccountName: testuser
mail: testuser@corp.example.com
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to <switch-ip> port 443: Connection refused` | Verify the switch IP is correct and the management interface is reachable with `ping <switch-ip>` before retrying. |
    | `ldap_sasl_bind(SIMPLE): Can't contact LDAP server (-1)` | Confirm LDAP server hostname resolves and port 636 is accessible; check firewall rules and DNS with `nslookup ldaps://ldap.corp.example.com`. |
    | `ldap_bind: Invalid credentials (49)` | Verify the service account password is correct and the DN path matches your Active Directory structure. |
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

```text title="Expected output"
==> /opt/sannav/logs/server.log <==
2024-01-15 14:32:18.456 [INFO] SANnav Server started on 0.0.0.0:8443
2024-01-15 14:32:45.123 [INFO] Database connection pool initialized: 20 connections
2024-01-15 14:33:02.789 [INFO] License validation successful - Enterprise Edition
2024-01-15 14:35:11.234 [WARN] Fabric discovery cycle 3 completed: 247 devices scanned
2024-01-15 14:36:55.567 [INFO] Event queue processed: 1,234 events in 2.3s

==> /opt/sannav/logs/discovery.log <==
2024-01-15 14:33:15.891 [INFO] Starting discovery on fabric: prod-fabric-01
2024-01-15 14:33:42.456 [INFO] Discovered 156 switches, 892 ports active
2024-01-15 14:34:18.123 [INFO] Zoning configuration retrieved: 34 zones
2024-01-15 14:35:05.789 [WARN] Device 10.50.12.45 (switch-core-02) response time: 1247ms

==> /opt/sannav/logs/event-engine.log <==
2024-01-15 14:32:50.234 [INFO] Event engine initialized with 8 worker threads
2024-01-15 14:33:21.567 [INFO] Alert rule engine loaded: 156 rules active
2024-01-15 14:34:44.891 [INFO] Event correlation: 23 related events grouped
2024-01-15 14:36:12.345 [INFO] Notification sent to syslog: 12 alerts

Upgrade log (empty or not present):
cat: /opt/sannav/logs/upgrade.log: No such file or directory

ERROR|FATAL|Exception search results:
2024-01-14 22:15:33.456 [ERROR] Connection timeout to fabric switch 10.50.8.12 after 30s
2024-01-14 23:42:18.789 [ERROR] SNMP trap processing failed: Invalid OID format
2024-01-13 18:05:22.123 [FATAL] Database connection lost - reconnecting...
2024-01-13 18:05:24.567 [ERROR] Exception in thread "EventProcessor-3": java.net.SocketTimeoutException

Jan 15 14:32:18 sannav-prod systemd[1]: Started SANnav Application Server.
Jan 15 14:32:45 sannav-prod sannav[2847]: Database pool initialized
Jan 15 14:33:02 sannav-prod sannav[2847]: License check passed
Jan 15 14:35:11 sannav-prod sannav[2847]: Fabric discovery completed
Jan 15 14:36:55 sannav-prod sannav[2847]: Event processing: queue depth 234
```

!!! warning "Common errors"
    **`cat: /opt/sannav/logs/upgrade.log: No such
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

```text title="Expected output"
Filesystem      Size  Used Avail Use% Mounted on
/dev/sda1       500G  287G  213G  58% /
/dev/sda2       200G  156G   44G  78% /opt
/dev/sdb1      1000G  892G  108G  89% /data
tmpfs            32G     0   32G   0% /dev/shm
/dev/sdc1       2000G 1847G  153G  92% /backup

4.2T	/opt/sannav/data/

892G	/opt/sannav/data/postgres/
1.8T	/opt/sannav/data/influxdb/

              total        used        free      shared  buff/cache   available
Mem:            64Gi        48Gi        8.2Gi       2.1Gi        7.8Gi        14Gi
Swap:           16Gi        6.2Gi        9.8Gi

 10:47:23 up 127 days, 14:32,  3 users,  load average: 2.14, 2.08, 1.97
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `du: cannot access '/opt/sannav/data/': Permission denied` | Run the command with `sudo` or ensure the user has read permissions on the SANnav data directory. |
    | `Filesystem /opt/sannav/data/ is 100% full` | Archive or delete old metrics data from InfluxDB or PostgreSQL, or expand the underlying storage volume. |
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
