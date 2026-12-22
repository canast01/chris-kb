---
tags:
  - networking
description: "SNMP communities for version 2c: why they aren't safe, how to limit them on Linux, Cisco and Arista, and how to change them without a gap."
---
# SNMP Communities

<div class="kb-summary">
A community is a password that everyone shares and that crosses the network as plain text. Only use it for devices that can't do version 3, and limit it to the monitoring system.

*Applies to: SNMP v1 and v2c · Linux with Net-SNMP · Cisco IOS XE · Arista EOS*
</div>

```d2
direction: right

m: "Monitoring system\n10.10.0.20"
o: "Any other computer"
a: "Access list\non the device"
d: "Read-only access"

m -> a: "right community"
a -> d: "allowed"
o -> a: "right community" {style.stroke-dash: 4}
a -> o: "no answer" {style.stroke-dash: 4}
```

!!! warning "Anyone who can capture the traffic can read it"
    A long and random community doesn't help against this. Only the access list and a separate management network do. The real solution is [SNMPv3](../snmpv3/index.md).

## Linux

In `/etc/snmp/snmpd.conf`:

```text
rocommunity <community> 10.10.0.20
```

Remove the lines with `public`, and check that `agentAddress` lists the management address and not only `127.0.0.1`. Then:

```bash
sudo systemctl restart snmpd
sudo ss -ulpn 'sport = :161'
```

## Cisco IOS XE

```text
ip access-list standard SNMP-MGMT
 permit host 10.10.0.20
!
snmp-server community <community> RO SNMP-MGMT
no snmp-server community public
no snmp-server community private
```

Check it with `show snmp community` and `show ip access-lists SNMP-MGMT`.

## Arista EOS

```text
ip access-list standard SNMP-MGMT
   permit host 10.10.0.20
!
snmp-server community <community> ro SNMP-MGMT
```

## Test

```bash
# From the monitoring system: must answer
snmpget -v2c -c "$COMMUNITY" 10.0.0.1 1.3.6.1.2.1.1.5.0

# From another computer: must time out
```

Read the community into a variable (`read -rs COMMUNITY`), so it isn't in the history of your shell.

## Never use write access

With a read-write community, others can change the configuration, and on some devices copy it or turn off ports. No monitoring needs it. Find it on your devices:

```text
show running-config | include snmp-server community
```

Every line with `RW` should go. First find out whether an old tool still uses it.

## Change a community without a gap

1. Add the new community on the device, next to the old one.
2. Change the monitoring system, and check that values arrive.
3. Remove the old community.

Do the same when somebody with access leaves, or better, use this chance to move to version 3.

## Sources

- [snmpd.conf(5)](http://www.net-snmp.org/docs/man/snmpd.conf.html)
- [Cisco: Secure SNMP](https://www.cisco.com/c/en/us/support/docs/ip/simple-network-management-protocol-snmp/20370-snmpsecurity-20370.html)

## See also

- [SNMPv3](../snmpv3/index.md)
- [Polling](../polling/index.md)
