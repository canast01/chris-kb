---
tags:
  - brocade
  - sannav
  - san
  - networking
  - firewall
  - ports
description: "Every firewall port for Brocade SANnav 3.0.1x, from Broadcom: web access, switches, alerts, performance data, email and login servers."
---
# Brocade SANnav — Ports and Network Requirements

<div class="kb-summary">
The firewall ports that SANnav 3.0.1x needs, from Broadcom, and how to test them.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: right
b: "Browser or script"
s: "SANnav"
w: "Switches"
o: "Email and login servers"
b -> s: "443"
s -> w: "443, 22, 161"
w -> s: "162, 6514, 2222, 18082, 19094"
s -> o: "587, 636"
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** your network team, and a login on the SANnav server
- **Storage traffic:** SANnav manages the switches. If it's down, storage traffic normally keeps going
- **Changes:** get approval, and agree on a time, before you change anything

!!! warning "The old port list was incomplete"
    It left out the ports for performance data, file transfers and secure syslog. **If you used it for your firewall rules, compare them with this page.**

## Into SANnav

| Port | From | Used for |
|---|---|---|
| **443** TCP | Browsers and scripts | Web page and REST API |
| **80** TCP | Browsers | Sends people to HTTPS. Not needed if you turned that off |
| **22** TCP | Admin computers | SSH to the server |
| **2222** TCP | Switches and clients | SANnav's own file transfers, such as firmware and support files |
| **162** UDP | Switches | SNMP alerts |
| **6514** TCP | Switches | Secure syslog |
| **514** UDP | Switches | Plain syslog. Not needed if you use 6514 |
| **18082** TCP | Switches | Describes the performance data. Fabric OS 9.0.1 and later |
| **19094** TCP | Switches | Performance data, from switches with IPv4 |
| **19095** TCP | Switches | Performance data, from switches with IPv6 |

## Out of SANnav

| Port | To | Used for |
|---|---|---|
| **443** TCP | Switches | Managing them |
| **80** TCP | Switches | Only if you chose HTTP. **Use HTTPS** |
| **22** TCP | Switches | Status and diagnostics |
| **161** UDP | Switches | SNMP performance data |
| **443** TCP | vCenter | Only if you add vCenter to SANnav |
| **587**, **465** or **25** TCP | Mail server | Email: 587 with TLS, 465 with SSL, 25 without encryption |
| **636** TCP | LDAP server | Logins with SSL |
| **389** TCP | LDAP server | Logins without SSL. **Use 636** |
| **3269** TCP | Global Catalog server | Logins, if you use it |
| **9443** TCP | Dell Secure Connect Gateway | Only for Dell Call Home |

DNS and NTP must also be open. If you changed a port during installation, open that one instead. Disaster recovery needs more ports. This list is from [Broadcom's guide](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-installation-and-migration/3-0-1x/smp-vm-baremetal-deployment/pre-installation-checks/v25436141.html).

## Check the Ports

**On the SANnav server**, as root, the menu shows which ports are open (choice **6**):

```bash
cd <prerequisites_home>/bin
./sannavcc
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

**From SANnav to a switch:**

```bash
nc -zv <switch-ip> 443
nc -zv <switch-ip> 22
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

**From another computer to SANnav:**

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://<sannav-name>/
nc -zv <sannav-name> 19094
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

If `curl` shows a certificate error, don't skip the check. See [the certificate warning](../operations/common-issues.md#the-browser-shows-a-certificate-warning).

`nc` can't prove that a UDP port such as 162 is open. Send a test alert instead. See [Alerts Don't Arrive](../troubleshooting/common-issues.md#alerts-dont-arrive).

The switch can also block SANnav. On the switch, `ipfilter --show` lists its rules.

## Verify

- The menu shows every port you need as open
- A test alert arrives, and charts have new data

## See also

- [Brocade SANnav — How It Works](how-it-works.md)
- [Fabric OS — Ports](../../fabric-os/architecture/ports.md)
- [Cisco MDS — Ports](../../../cisco/mds/architecture/ports.md)
