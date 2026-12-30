---
tags:
  - architecture
  - san
description: "Connect Cisco MDS switches to Nexus Dashboard, sign-in servers, syslog, SNMP, time servers, blade switches and automation."
---
# Cisco MDS — Integrations

<div class="kb-summary">
What an MDS switch connects to, and how to set it up.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: down
m: "MDS switch"
nd: "Nexus Dashboard"
aaa: "Sign-in server"
log: "Log server"
ntp: "Time server"
snmp: "Monitoring"
api: "Scripts (NX-API)"
nd -> m: "manages"
api -> m: "asks"
m -> aaa: "checks logins"
m -> log: "sends logs"
m -> ntp: "asks the time"
m -> snmp: "sends traps"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.


## Before you begin

- **Access:** an account with the `network-admin` role
- **Changes:** these settings don't touch storage traffic, except NPV mode, which **erases the switch**
- **Save** at the end with `copy running-config startup-config`

## Nexus Dashboard

Nexus Dashboard manages all your switches in one place. It needs SNMPv3 and SSH, with the same account on every switch of the fabric. It receives traps on UDP **2162**, not 162. See [Nexus Dashboard](../../nexus-dashboard/index.md).

## Time

```text
configure terminal
ntp server <time-server-1> prefer
ntp server <time-server-2>
end
show ntp peer-status
```

Without the right time, you can't compare logs, and certificates can fail. More: [NTP](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fundamentals/cisco-mds-9000-nx-os-fundamentals-configuration-guide-9x/configuring_ntp.html).

## Logs

```text
configure terminal
logging server <log-server> 5 secure
syslog priority 1 msg "test message"
end
```

`5` sends notices and everything more serious. `secure` uses TLS, on TCP **6514**. It needs certificates on the switch first, and 9.2(1) or later. Without `secure`, logs go to UDP 514 in **plain text**. The second command sends a test. Check that it arrives. More: [Message logging](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/system-management/cisco-mds-9000-nx-os-system-management-configuration-guide-9x/configuring_system_message_logging.html).

## Alerts by SNMP

Use SNMPv3. Versions 1 and 2c send their password in plain text.

```text
configure terminal
snmp-server user <name> network-operator auth sha <password> priv aes-128 <password>
end
show snmp user
```

Then add the receiver. `priv` encrypts the traps. The default port is 162:

```text
configure terminal
snmp-server host <receiver> traps version 3 priv <name> udp-port 162
end
```

More: [SNMP](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/system-management/cisco-mds-9000-nx-os-system-management-configuration-guide-9x/configuring_snmp.html).

## Sign-In Servers

TACACS+, RADIUS and LDAP work. See [Authentication](../security/authentication.md).

## Blade Switches and Virtual Machines

| You have | Turn on | Where |
|---|---|---|
| Several WWPNs on one port, such as virtual machines or a blade switch | `feature npiv` | On the MDS switch that they connect to |
| An MDS switch that should act like a host | `feature npv` | On the edge switch |

!!! danger "`feature npv` erases the switch"
    It deletes the configuration and restarts the switch. Copy the configuration to another system first.

NPIV is off by default, and applies to the whole switch. `switchport mode NP` belongs to the **uplink of an NPV switch**, not to ports that need NPIV. More: [NPV](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/interfaces/cisco-mds-9000-nx-os-interfaces-configuration-guide-9x/configuring_npv.html).

## Automation

- **NX-API** answers over HTTPS on port **8443**. Turn it on with `feature nxapi`, and only if you use it. Turn off the HTTP port with `no nxapi http`. More: [NX-API](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/programmability/cisco-mds-9000-nx-os-programmability-guide-9x/nx_api.html)
- **SSH** is enough for the [scripts](../operations/scripts.md) on this site

## Hosts and Arrays

Check the support list of the **array vendor** for the switch version, the adapter and its driver. Cisco's [compatibility matrix](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/compatibility-matrix/cisco-mds-9000-nx-os-compatibility-matrix-9x.html) covers the switch, its modules and its SFPs.

## Verify

- `show ntp peer-status` lists your servers
- The test message is on the log server
- A person can log in with their company account, **and** the local account still works on the console

## See also

- [Ports](ports.md)
- [Authentication](../security/authentication.md)
- [Hardening](../security/hardening.md)
