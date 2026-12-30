---
tags:
  - san
  - security
description: "Protect Cisco MDS switches: security updates, sign-in, SSH, SNMPv3, access to mgmt0, unused features, ports and logs, in order."
---
# Cisco MDS — Hardening

<div class="kb-summary">
How to protect a switch, with the most important steps first.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: down
a: "1. Update to 9.4(5a)"
b: "2. Limit who can reach mgmt0"
c: "3. Personal accounts, strong SSH"
d: "4. Close what you don't use"
e: "5. Protect the fabric"
f: "6. Send logs away, and read them"
a -> b -> c -> d -> e -> f
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.


**Whoever controls a switch can cut hosts off from their storage**, or give a server access to disks that it shouldn't see.
## Before you begin

- **Access:** `network-admin`, and a **working console connection**
- **Changes:** **some steps can lock you out.** Keep one session open while you test in a second one
- **Names:** replace anything in `<angle_brackets>`, and the example VSANs, ports and names, with your own
- **Save** only after your test works. Until then, a restart brings the old settings back

## 1. Update

Run **9.4(5a)** or later. Older versions have [holes rated up to 9.8](../release-notes.md), and there's no workaround. See [Install and Upgrade](../operations/install-upgrade.md).

## 2. Limit Who Can Reach the Switch

The best protection is a separate management network, with a firewall in front of it. See [Ports](../architecture/ports.md).

You can add a filter on the switch. This one lets one network use SSH and SNMP:

```text
configure terminal
ip access-list MGMT-IN permit tcp <network> <wildcard-mask> any eq port 22
ip access-list MGMT-IN permit udp <network> <wildcard-mask> any eq port 161
interface mgmt0
  ip access-group MGMT-IN in
end
show ip access-list MGMT-IN
```

!!! danger "This can lock you out"
    **Everything that isn't on the list is blocked.** That can include the answers from your time, sign-in and DNS servers. Add a line for each one that you need, use the console, and test before you save.

- The mask is a **wildcard** mask. For a /24 network it's `0.0.0.255`
- One interface has **one** incoming filter. A second one replaces the first
- `mgmt0` is a reserved name for a filter

More: [Access lists](https://www.cisco.com/c/en/us/td/docs/switches/datacenter/mds9000/sw/8_x/config/security/cisco_mds9000_security_config_guide_8x/configuring_ipv4_and_ipv6_acl.html). That guide is for 8.x, so check the command on your version with `?`.

## 3. Sign-In

- [ ] Personal accounts on a sign-in server. See [Authentication](authentication.md)
- [ ] One local account for emergencies, with its password in a safe
- [ ] Only the rights that people need. See [Access Control](access-control.md)
- [ ] `password strength-check` is on
- [ ] SSH keys of 2048 bits or more. See [Encryption](encryption.md)

### Slow Down Password Guessing

This is off by default:

```text
configure terminal
login block-for 100 attempts 5 within 60
end
show login
```

After 5 wrong passwords in 60 seconds, the switch refuses SSH logins for 100 seconds. **That includes yours.** The console is your way in.

### Close Idle Sessions

```text
configure terminal
line vty
  exec-timeout 15
line console
  exec-timeout 15
end
```

The default is 30 minutes.

## 4. Close What You Don't Use

```text
show feature
```

| Feature | Advice |
|---|---|
| Telnet | Off by default. Keep it off |
| NX-API | Only if you use it. Turn off HTTP with `no nxapi http` |
| SNMPv1 and v2c | Remove the communities, and use SNMPv3 |

```text
show snmp community
configure terminal
no snmp-server community <name>
snmp-server globalEnforcePriv
end
```

`globalEnforcePriv` refuses SNMPv3 that isn't encrypted. Check your monitoring first.

**Before you turn off a feature,** find out who uses it. Turning it off also deletes its settings.

## 5. Protect the Fabric

| Step | How |
|---|---|
| Unused ports | `shutdown`, and not in a production VSAN |
| Default zone | **Deny**. Check with `show zone status` |
| Only known devices on a port | [Port security](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/security/cisco-mds-9000-nx-os-security-configuration-guide-9x/configuring_port_security.html) |
| Only known switches in the fabric | [Fabric binding](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/security/cisco-mds-9000-nx-os-security-configuration-guide-9x/configuring_fabric_binding.html) |
| Switches prove who they are | [FC-SP](authentication.md#between-switches) |

**Port security** can learn the devices that are there now. Do that when all of them are logged in. A device that's missing from the list can't log in later. **Fabric binding** needs a list of switch WWNs on every switch.

## 6. Logs

- [ ] Logs go to another system, with TLS. See [Logs](../architecture/integrations.md#logs)
- [ ] The time is right
- [ ] Someone reads `show accounting log` each month
- [ ] There's an alert for new accounts, zoning changes and failed logins

## Verify

- `show version` shows 9.4(5a) or later
- From a computer outside the management network, port 22 doesn't answer
- `show snmp community` is empty
- `show feature` lists nothing that you don't know
- The emergency account works on the console
- Monitoring, backup and Nexus Dashboard still work

Cisco also has a [general hardening guide](https://sec.cloudapps.cisco.com/security/center/resources/securing_nx_os.html) for NX-OS. Not every command in it exists on MDS.

## See also

- [Authentication](authentication.md)
- [Access Control](access-control.md)
- [Encryption](encryption.md)
