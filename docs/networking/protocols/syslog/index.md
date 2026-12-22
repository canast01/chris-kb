---
tags:
  - networking
description: "Collect logs in one place: rsyslog with TLS and a queue, a collector, ESXi and network devices, Windows event forwarding, and lost messages."
---
# Syslog and Central Logs

<div class="kb-summary">
Send all logs to a second system at once. Then you can still read them if a server is broken, and an attacker can't erase them.

*Applies to: rsyslog 8 on RHEL and Ubuntu · VMware ESXi 8 · Cisco IOS XE · Windows Server*
</div>

```d2
direction: right

l: "Linux\nTLS 6514"
e: "ESXi\nTLS 1514 or 6514"
n: "Switches\nUDP or TCP 514"
w: "Windows\nWinRM 5985 or 5986"
c: "Collector\n(rsyslog)"
wc: "Windows collector"
s: "Search and alarms\n(SIEM)"

l -> c
e -> c
n -> c
w -> wc
c -> s
wc -> s
```

## Choose the transport

| Transport | Port | Lost messages | Readable on the way |
|---|---|---|---|
| UDP | 514 | Yes, without a notice | Yes |
| TCP | 514 | Few | Yes |
| **TCP with TLS** | 6514 | Few | No |

Use TLS wherever the device can do it. Leave UDP for devices that can't do anything else, and only in the management network.

## Linux: send

Install the package `rsyslog-gnutls`. Then create `/etc/rsyslog.d/90-forward.conf`:

```text
global(
  DefaultNetstreamDriverCAFile="/etc/pki/rsyslog/ca.pem"
)

action(
  type="omfwd"
  target="logs.example.com" port="6514" protocol="tcp"
  StreamDriver="gtls" StreamDriverMode="1"
  StreamDriverAuthMode="x509/name"
  StreamDriverPermittedPeers="logs.example.com"
  queue.type="LinkedList"
  queue.filename="fwd_logs"
  queue.maxDiskSpace="1g"
  queue.saveOnShutdown="on"
  action.resumeRetryCount="-1"
)
```

- `x509/name` checks the name in the collector's certificate.
- The **queue** is important. Without it, messages get lost while the collector is down, and `rsyslog` can even hold up the server.

```bash
sudo rsyslogd -N1                       # checks the files
sudo systemctl restart rsyslog
logger -t TEST "forwarding test from $(hostname)"
```

## Linux: collect

`/etc/rsyslog.d/10-collector.conf` on the collector:

```text
global(
  DefaultNetstreamDriverCAFile="/etc/pki/rsyslog/ca.pem"
  DefaultNetstreamDriverCertFile="/etc/pki/rsyslog/logs.crt"
  DefaultNetstreamDriverKeyFile="/etc/pki/rsyslog/logs.key"
)
module(load="imtcp" StreamDriver.Name="gtls" StreamDriver.Mode="1" StreamDriver.AuthMode="anon")
input(type="imtcp" port="6514" ruleset="remote")

template(name="PerHost" type="string" string="/var/log/remote/%FROMHOST-IP%/%$YEAR%-%$MONTH%-%$DAY%.log")
ruleset(name="remote") {
  action(type="omfile" dynaFile="PerHost" fileCreateMode="0640" dirCreateMode="0750")
}
```

`anon` means that the clients don't need a certificate. The folder uses the IP address, because a sender can write any name into a message. Open the port only for your networks, give `/var/log/remote` a file system of its own, and delete old files automatically.

## Other systems

### ESXi

```bash
esxcli system syslog config set --loghost='ssl://logs.example.com:6514'
esxcli system syslog reload
esxcli network firewall ruleset set --ruleset-id=syslog --enabled=true
esxcli system syslog mark --message="forwarding test"
```

ESXi has to trust the CA of the collector.

### Cisco IOS XE

```text
service timestamps log datetime msec localtime show-timezone
logging host 10.10.0.30
logging trap informational
logging source-interface Loopback0
```

### Windows

Windows doesn't speak syslog. Use its own forwarding: on the collector, run `wecutil qc`, create a subscription in Event Viewer, and tell the servers the address of the collector with a Group Policy (**Configure target Subscription Manager**). For security logs, the account `NETWORK SERVICE` has to be in the group **Event Log Readers** on each server.

```powershell
Get-WinEvent -LogName ForwardedEvents -MaxEvents 20
wecutil gr <subscription-name>     # state of each server
```

Many SIEM products have an agent of their own that does this.

## Severity

| Number | Name | Example |
|---|---|---|
| 0 | Emergency | The system can't be used |
| 1 | Alert | Act at once |
| 2 | Critical | Hardware failure |
| 3 | Error | An operation failed |
| 4 | Warning | Disk is 85% full |
| 5 | Notice | Configuration changed |
| 6 | Informational | Somebody signed in |
| 7 | Debug | Only for finding an error |

A **smaller** number is more important. "Error and worse" is 0 to 3. Send up to 6 (informational), because sign-ins are often only there. Don't send debug messages permanently.

## Search on one server

```bash
journalctl -p err -b                                   # errors since the start
journalctl -u nginx --since "1 hour ago"
journalctl -k                                          # kernel
journalctl --disk-usage
```

Limit the size with `SystemMaxUse=2G` in `/etc/systemd/journald.conf`. On some systems, the journal is lost at a restart. To keep it, set `Storage=persistent`.

## Messages are missing

| Problem | First step |
|---|---|
| Nothing from one server | `sudo journalctl -u rsyslog -n 30` there, then `nc -vz logs.example.com 6514` |
| `certificate validation failed`, `peer name not authorized` | Name or CA. See [TLS](../tls/troubleshooting/index.md) |
| Nothing from all of them | Collector: disk full (`df -h`), certificate expired |
| Works by hand, not as a service | SELinux: `sudo ausearch -m avc -ts recent` |
| Wrong time or order | [NTP](../ntp/validation/index.md) and time zone |
| UDP messages are missing | The buffer is too small or a firewall. Change to TCP |
| Only some messages arrive | The limit per program: `RateLimitBurst` in journald |

The most important alarm is **"no messages from this server for an hour"**. A server that has stopped sending doesn't report it by itself.

## Take care with the contents

Logs often contain names, addresses, and sometimes passwords that somebody typed into the wrong field. Limit who may read them, and set how long you keep them.

## Sources

- [rsyslog: omfwd](https://www.rsyslog.com/doc/configuration/modules/omfwd.html)
- [Red Hat: TLS-encrypted remote logging](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/observe-configuring_tls_encrypted_remote_logging)
- [Microsoft: Windows Event Forwarding](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/use-windows-event-forwarding-to-assist-in-intrusion-detection)
- [RFC 5424: The Syslog Protocol](https://www.rfc-editor.org/rfc/rfc5424)

## See also

- [NTP](../ntp/index.md)
- [TLS](../tls/index.md)
