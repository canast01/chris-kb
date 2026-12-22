---
title: SNMPv3
tags:
  - networking
description: "Set up SNMPv3 with authentication and encryption on Linux and Cisco: users, groups, engine ID, tests, and a safe move from version 2c."
---

# SNMPv3

<div class="kb-summary">
SNMPv3 has users with a password for the sign-in and a second one for encryption. Always use the level authPriv with SHA and AES.

*Applies to: Linux with Net-SNMP 5.8 and later · Cisco IOS XE 17 · Prometheus snmp_exporter*
</div>

```d2
direction: right

u: "User: monitor"
a: "Password 1\nSHA-256: who are you?"
p: "Password 2\nAES: nobody can read it"
g: "Group\nmay only read"
d: "Values"

u -> a -> p -> g -> d
```

## Levels

| Level | Sign-in | Encryption | Use it |
|---|---|---|---|
| `noAuthNoPriv` | No | No | Never. Not better than a community |
| `authNoPriv` | Yes | No | Only if a device can't encrypt |
| `authPriv` | Yes | Yes | **Always** |

Don't use MD5 and DES any more. Take SHA-256 if both sides can do it, or else SHA. AES with 128 bits works everywhere. With 192 and 256 bits, manufacturers use different methods, so test it before you choose it for all devices.

## Linux

Stop the service first. Otherwise, it overwrites the change:

```bash
sudo systemctl stop snmpd
read -rs AUTH; read -rs PRIV
sudo net-snmp-create-v3-user -ro -a SHA-256 -A "$AUTH" -x AES -X "$PRIV" monitor
sudo systemctl start snmpd
```

`-ro` allows only reading. Without it, the user may write. The script adds a line `rouser monitor`. Change it to `rouser monitor priv` in `/etc/snmp/snmpd.conf`, so that requests without encryption are refused.

On Debian and Ubuntu, the script is in the package `libsnmp-dev`.

## Cisco IOS XE

```text
ip access-list standard SNMP-MGMT
 permit host 10.10.0.20
!
snmp-server view MONITOR iso included
snmp-server group MONITOR-RO v3 priv read MONITOR access SNMP-MGMT
snmp-server user monitor MONITOR-RO v3 auth sha <password1> priv aes 128 <password2>
```

Newer versions also have `auth sha-2 256`. Check it with `show snmp user` and `show snmp group`.

!!! note "The user isn't in the running configuration"
    `show running-config` doesn't show users with a password. So a backup of the configuration doesn't contain them, and after replacing a device you have to create them again. Write this into your procedure.

## Test

```bash
snmpget -v3 -l authPriv -u monitor -a SHA-256 -A "$AUTH" -x AES -X "$PRIV" 10.0.0.1 1.3.6.1.2.1.1.5.0
```

To keep passwords out of the list of processes, put them into `~/.snmp/snmp.conf` (`chmod 600`):

```text
defVersion 3
defSecurityLevel authPriv
defSecurityName monitor
defAuthType SHA-256
defAuthPassphrase <password1>
defPrivType AES
defPrivPassphrase <password2>
```

Then `snmpget 10.0.0.1 1.3.6.1.2.1.1.5.0` is enough.

## Engine ID

Every device has its own engine ID, and the passwords are stored in a form that only fits this ID.

- If the ID changes, all users on that device stop working and have to be created again.
- Two devices with the **same** ID, often from cloned virtual machines, cause errors that come and go.
- For traps, the receiver needs the engine ID of the **sender**. See [Traps](../traps/index.md#receive-version-3-traps).

```text
show snmp engineID
```

## Errors

| Message | Cause |
|---|---|
| `Unknown user name` | The user doesn't exist, or the engine ID has changed |
| `Authentication failure` | Wrong first password, or another algorithm |
| `Decryption error`, or a timeout | Wrong second password, or another AES length |
| `Unsupported security level` | The device requires encryption, and you asked without it |
| `Not in time window` | The device restarted, or its counter is wrong. Try again, then look at its clock and engine ID |

## Move from version 2c

1. Set up version 3 on the device, next to 2c.
2. Change it in the monitoring system, and compare the values for a day.
3. Remove the community.
4. Look for forgotten ones: `show running-config | include community`.

## Sources

- [net-snmp-create-v3-user](https://github.com/net-snmp/net-snmp/blob/master/man/net-snmp-create-v3-user.1.def)
- [snmpd.conf(5)](http://www.net-snmp.org/docs/man/snmpd.conf.html)
- [Cisco: SNMP configuration guide, IOS XE 17](https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/snmp/configuration/xe-17-x/snmp-xe-17-book/nm-snmp-cfg-snmp-support.html)

## See also

- [Communities](../communities/index.md)
- [Traps](../traps/index.md)
