---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "Fix common SANnav problems: switches that cannot be reached, missing alerts, empty charts, login failures and firmware jobs that fail."
---
# Brocade SANnav — Troubleshooting Common Issues

<div class="kb-summary">
Fix common SANnav problems: switches it can't reach, missing alerts, empty charts, failed logins and failed firmware jobs.

*Applies to: Brocade SANnav Management Portal 3.0*
</div>

```d2
direction: down
q1: "Does the login page open?" {shape: diamond}
srv: "Check SANnav's status and disk space"
q2: "Can SANnav reach the switch?" {shape: diamond}
net: "Check port 443, filters and login"
q3: "Alerts or charts missing?" {shape: diamond}
snmp: "Test SNMP and Syslog in the menu"
tel: "Test Telemetry in the menu"
q1 -> srv: "No"
q1 -> q2: "Yes"
q2 -> net: "No"
q2 -> q3: "Yes"
q3 -> snmp: "Alerts"
q3 -> tel: "Charts"
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.0 and 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** a SANnav login, and the `sannavmgr` account on the server
- **Gather first:** the time it started, the switches affected, and any change to passwords, certificates, firewalls or versions
- **Good to know:** SANnav manages the switches. **If it's down, storage traffic normally keeps going**

**Start with the firewall.** Broadcom says that closed ports are the most common cause of problems. See [SANnav ports](../architecture/ports.md).

## SANnav Can't Find or Reach a Switch

1. From the SANnav server, test the switch's HTTPS port:

```bash
nc -zv <switch-ip> 443
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

2. On the switch, run `ipfilter --show`. The filter must allow SANnav's address
3. Check that SANnav and the switch use the same choice of HTTP or HTTPS
4. Check the login that SANnav has for the switch. It can't use `root` or `maintenance`
5. Check that SANnav supports the switch's version
6. Check the delay with `ping`. It must be **100 ms or less**

| Message or event | What to do |
|---|---|
| **Fabric already discovered** | An old entry may still be there. Find out what it is before you delete it |
| **`SSMP-DISC-3013`** | SANnav can't reach the seed switch, the one it uses to read the fabric |
| **`SSMP-DISC-3009`** | SANnav is moving to another seed switch |
| Only one switch appears | The seed may be in Access Gateway mode. Use a different switch |

## Alerts Don't Arrive

As `sannavmgr`, start the SANnav menu and choose **8) Monitor and Troubleshoot SANnav**. In 3.0.0, the menu command also needs an option, so follow the guide for your version:

```bash
cd <install_home>/bin
./sannavcc
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Then choose **7) Troubleshoot SNMP and Syslog**. It tests the ports, the SNMP login and the alert address for the switches you name.

| Port into SANnav | Used for |
|---|---|
| **162** UDP | SNMP alerts |
| **514** | Syslog |
| **6514** | Secure Syslog |

To send test alerts, run `snmptraps --send` on the switch. **It sends every kind of alert to every receiver**, so tell the monitoring team first. To send only one, add `-trap_name <name>`.

## Charts Are Empty

Use the same menu, and choose **8) Troubleshoot Telemetry**. The switches send this data **to** SANnav, so these ports must be open in that direction:

| Port into SANnav | Used for |
|---|---|
| **18082** TCP | Describes the data |
| **19094** TCP | The data, from switches with IPv4 |
| **19095** TCP | The data, from switches with IPv6 |

Also check the clocks. SANnav can fail to save data if the times differ by **more than 10 seconds**.

## People Can't Log In

| Problem | What to check |
|---|---|
| **This external user does not have a role/AOR assigned** | The person needs a role and an area of responsibility (AOR) in SANnav |
| **Invalid username or password**, with Active Directory | With SSL/TLS, use `name@domain`. Without it, use just `name` |
| The page keeps loading after login | The browser may no longer trust the certificate. Close it, open it again, and **check the certificate is really yours** before you accept it |

## Firmware or Support File Jobs Fail

- Check port **2222**, which SANnav uses for file transfers
- Check for an SSH settings mismatch. Broadcom's fix resets the switch's SSH ciphers to the defaults. **That also undoes your security hardening and drops open sessions**, so ask the security team first
- For a stuck firmware job, run `firmwaredownloadstatus` on the switch. **Don't restart it halfway through**

## Verify resolution

- The switch shows as reachable
- A test alert arrives
- Charts have new data

## See also

- [SANnav — Diagnostics](diagnostics.md)
- [SANnav — Escalation](escalation.md)
- [Fabric OS — Common Issues](../../fabric-os/troubleshooting/common-issues.md)
