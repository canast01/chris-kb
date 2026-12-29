---
tags:
  - recoverpoint
  - dell
  - networking
  - firewall
  - ports
  - replication
  - dr
description: "RecoverPoint firewall ports: between sites, inside a cluster, and to management and outside servers."
---
# Dell RecoverPoint — Ports and Network Requirements

<div class="kb-summary">
Which ports RecoverPoint needs between sites, inside a cluster, and to other servers.

*Applies to: RecoverPoint 4.1 and 5.1, and RecoverPoint for VMs 6.1, as marked*
</div>

!!! danger "Don't use port lists from old versions of this page"
    The old lists on this site **were wrong and didn't match each other**. If you used one for a firewall rule, compare the rule with Dell's Security Configuration Guide for your version. **Don't remove a live rule until the network owner has checked what uses it.**

```d2
direction: right
adm: "Admin computers"
a: "RecoverPoint cluster: site A"
b: "RecoverPoint cluster: site B"
ext: "DNS, NTP, mail, syslog, LDAP"
adm -> a: "443, 22"
a <-> b: "5010, 5020, 5040"
a -> ext: "Only what you use"
```

## Before you begin

- **Version:** get Dell's Security Configuration Guide for your **exact** version. Ports change between versions
- **Addresses:** know the management (LAN) and replication (WAN) address of every appliance (RPA)
- **Approval:** get the network owner's approval for every rule

## Between sites

These use the **WAN** addresses. Every RPA must reach every RPA at the other site, **in both directions**.

| Port | Protocol | Use | If it's blocked |
|---|---|---|---|
| **5010, 5020, 5040** | TCP and UDP | Replication | **No replication** |
| ICMP echo | ICMP | Listed for RP4VMs 6.1: installing clusters and adding appliances | Installation fails |
| 22 | TCP | Diagnostic tools | Tools fail. Replication continues |
| 5001 | TCP | Speed test | No speed test. Replication continues |
| 5060 | TCP and UDP | Speed test | No speed test. Replication continues |
| 5080 | TCP and UDP | Connection test (4.1) | No connection test |
| 5081 | UDP | Connection test (4.1) | No connection test |
| 5100 | TCP and UDP | Adding another cluster (4.1) | You can't add a cluster |
| 5200, 5201, and a range from 5202 to 5999 | UDP | Better transfer over a poor WAN (4.1) | Falls back to port 5040 |
| 9999 | UDP | Connection test (4.1) | No connection test |

For the 5202 range, the 4.1 guide needs **at least 50 ports in a row, starting at 5202**.

## Inside one cluster

| Port | Protocol | Use |
|---|---|---|
| 123 | TCP and UDP | Same time on every RPA |
| **5020** | TCP and UDP | Cluster management. **Without it, there's no replication** |
| 5021 | TCP and UDP | Storage process |
| **5042, 5044** | TCP | Splitter to RPA, **if your splitter uses IP**. Without them, there's no replication |
| 5045, 5050 | TCP and UDP | Symmetrix (VMAX) splitter |
| 5095 | TCP | Upgrades without an outage (4.1) |
| 6015 | UDP | Choosing the cluster leader (4.1) |

A splitter in the array uses **Fibre Channel**, or iSCSI (TCP 3260) with virtual RPAs and VNX. That's zoning and masking, not a firewall rule.

## Management

| Port | From | To | Use |
|---|---|---|---|
| **443** TCP | Admin computers | RPA | The web interface, and downloading logs |
| **22** TCP | Admin computers | RPA | The command line (CLI) |
| 7225 TCP | Management tools, VPLEX, Unisphere | RPA | The management API (HTTPS). The 5.1 guide also lists UDP |
| 8082 TCP | Deployment Manager | Every RPA in every cluster | Install, upgrade and collect logs |
| 443 TCP | RPA | vCenter, VNX, VPLEX, XtremIO, Dell's remote support | Array and vCenter details, and support |
| 7115 TCP | Site Recovery Manager | RPA | Only for a very old adapter (SRA), up to 2.2.0.0 |

## Outside servers

**Only open the ones you use.** All of these go out from the RPA, except SNMP queries, which come in.

| Port | Use |
|---|---|
| 25 TCP | Email alerts |
| 53 TCP and UDP | DNS |
| 123 UDP | Time (NTP) |
| 161 TCP and UDP, 10161 TCP and UDP | SNMP queries. 10161 is the encrypted one |
| 162 TCP and UDP | SNMP alerts |
| 389 TCP, 636 TCP | LDAP. **Use 636**, which is encrypted |
| 514 TCP and UDP | Syslog |
| 20, 21, 989, 990 TCP | FTP and FTPS, for logs or system reports. **Plain FTP isn't encrypted** |

## Verify

1. Ask the network team to show the **allow and block counts** for each rule, in **both** directions
2. Check that every link between the sites is up:

```bash
ssh <cluster-mgmt-ip> -l admin   # or your own CLI user; the prompt is "RPA cluster>"
get_group_state output_entity=link
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

3. Check that alerts, time and sign-in still work

A port test from your own computer **proves little**: the RPA's own firewall may block you, but allow the other RPAs.

## See also

- [How It Works](how-it-works.md)
- [Hardening](../security/hardening.md)
- [Diagnostics](../troubleshooting/diagnostics.md)
- [RecoverPoint 4.1 Security Configuration Guide (copy)](https://usermanual.wiki/m/c72102d149525812d7013bc492ec06d3498f23caa5f8a9096c4c014c65a2635d.pdf)
