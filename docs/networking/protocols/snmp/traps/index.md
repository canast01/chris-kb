---
tags:
  - networking
description: "SNMP traps and informs: send them from Linux and Cisco, receive them with snmptrapd, handle version 3 engine IDs, and test the whole way."
---
# SNMP Traps

<div class="kb-summary">
A trap is an alarm that a device sends at once. Nobody confirms it, so it can get lost. That's why you need polling as well.

*Applies to: Linux with Net-SNMP · Cisco IOS XE · SNMP v2c and v3*
</div>

```d2
shape: sequence_diagram

d: "Switch"
r: "Receiver (UDP 162)"

d -> r: "Trap: port 1 is down"
r -> r: "Nobody knows if it arrived"
d -> r: "Inform: port 1 is down"
r -> d: "Received"
```

## Trap or inform?

| | Trap | Inform |
|---|---|---|
| Confirmed | No | Yes. The device sends it again if there's no answer |
| Load on the device | Very low | It has to remember open messages |
| Versions | All | v2c and v3 |

Use informs for the few alarms that must arrive, if the device supports them.

## Send

### Cisco IOS XE

```text
snmp-server host 10.10.0.20 version 3 priv monitor
snmp-server enable traps snmp linkdown linkup coldstart
snmp-server enable traps envmon
snmp-server enable traps config
```

`snmp-server enable traps` without anything after it turns on **all** of them. Then important ones get lost among hundreds. For ports with computers, turn off the link messages with `no snmp trap link-status` on the port.

### Linux

In `/etc/snmp/snmpd.conf`, for version 2c. The names are easy to confuse:

| Line | Sends |
|---|---|
| `trapsink <host> <community>` | Version **1** traps |
| `trap2sink <host> <community>` | Version 2c traps |
| `informsink <host> <community>` | Version 2c informs |

## Receive with snmptrapd

`/etc/snmp/snmptrapd.conf` has to say what's allowed. Without such a line, everything is thrown away:

```text
authCommunity log <community>
```

`log` only writes them down. `execute` also starts programs, so only allow it if you need it.

```bash
# Look at them in the foreground
sudo snmptrapd -f -Lo -c /etc/snmp/snmptrapd.conf

# As a service
sudo systemctl enable --now snmptrapd
sudo firewall-cmd --permanent --add-service=snmptrap && sudo firewall-cmd --reload
```

### Receive version 3 traps

For a trap, the engine ID of the **sender** counts. So the receiver needs one line for each device:

```text
createUser -e 0x<engine-id-of-the-device> monitor SHA <password1> AES <password2>
authUser log monitor priv
```

On Cisco, `show snmp engineID` shows it. If this line is missing, version 3 traps disappear without a message. For informs it's the other way round: there, the engine ID of the **receiver** counts.

## Test the whole way

```bash
# 1. Send a test alarm. 1.3.6.1.6.3.1.1.5.3 means "link down"
snmptrap -v2c -c "$COMMUNITY" 10.10.0.20 '' 1.3.6.1.6.3.1.1.5.3 1.3.6.1.2.1.2.2.1.1.1 i 1

# 2. Does it arrive at the receiver?
sudo tcpdump -ni any udp port 162
```

3. Does it appear in the monitoring system, and does somebody get a message?

Also do a real test: unplug a port that isn't used, and see if the alarm arrives.

## Standard traps

| OID | Meaning |
|---|---|
| `1.3.6.1.6.3.1.1.5.1` | Cold start: the device was started |
| `1.3.6.1.6.3.1.1.5.2` | Warm start: the service was restarted |
| `1.3.6.1.6.3.1.1.5.3` | Link down |
| `1.3.6.1.6.3.1.1.5.4` | Link up |
| `1.3.6.1.6.3.1.1.5.5` | Somebody asked with a wrong community or password |

## Problems

| Problem | Cause |
|---|---|
| `tcpdump` shows nothing | Wrong address on the device, a firewall, or this trap isn't turned on |
| `tcpdump` shows it, the log doesn't | `authCommunity` or `createUser` is missing |
| It comes from an unexpected address | Set the sender: `snmp-server trap-source Loopback0` |
| Hundreds in a minute | A port that goes up and down. Repair the cause, and turn off traps that nobody uses |

## Sources

- [snmptrapd.conf(5)](http://www.net-snmp.org/docs/man/snmptrapd.conf.html)
- [snmpd.conf(5): notifications](http://www.net-snmp.org/docs/man/snmpd.conf.html)

## See also

- [Polling](../polling/index.md)
- [Monitoring](../monitoring/index.md)
