---
tags:
  - networking
description: "Firewall rules for NTP: UDP 123, why a rule for the source port blocks clients, rules for Linux and Windows, and tests that really work."
---
# NTP Firewall Rules

<div class="kb-summary">
A client needs one rule: UDP to port 123 of the time server. Don't limit the client's own port, because modern clients use a different one each time.

*Applies to: Linux with firewalld · Windows · network firewalls*
</div>

```d2
direction: right

c: "Client\nany port above 1023"
f: "Firewall"
s: "Time server\nUDP 123"

c -> f: "request to 123"
f -> s: "allowed"
s -> f: "answer from 123"
f -> c: "allowed as an answer"
```

## Rules

| From | To | Port | Needed for |
|---|---|---|---|
| All systems | Your time servers | UDP 123 | Normal operation |
| Your time servers | External time servers | UDP 123 | Their own time |
| Your time servers | External servers with NTS | TCP 4460 | Signed time, if you use it |

Don't allow UDP 123 from all systems to the internet. Only your time servers need that.

## Linux

A **client** needs no rule in firewalld. Answers come in by themselves.

A **time server** needs this:

```bash
sudo firewall-cmd --permanent --add-rich-rule='rule family="ipv4" source address="10.0.0.0/8" service name="ntp" accept'
sudo firewall-cmd --reload
sudo firewall-cmd --list-rich-rules
```

With this rule, don't add `--add-service=ntp` as well, because that opens the port for everyone. chrony itself also needs an `allow` line for the network. See [Sources](../sources/index.md#your-own-time-server).

## Windows

Clients need nothing if outgoing traffic is allowed, which is the default. Domain controllers get their rule when they're promoted. For another Windows time server:

```powershell
New-NetFirewallRule -DisplayName "NTP server" -Direction Inbound -Protocol UDP -LocalPort 123 -RemoteAddress 10.0.0.0/8 -Action Allow
```

## Rules without state

An access list that doesn't remember connections needs both directions:

```text
! Cisco IOS XE: 10.0.0.11 is the time server, clients are behind this list
ip access-list extended CLIENTS-IN
 permit udp 10.20.0.0 0.0.255.255 host 10.0.0.11 eq 123
ip access-list extended CLIENTS-OUT
 permit udp host 10.0.0.11 eq 123 10.20.0.0 0.0.255.255
```

## Test

UDP has no connection, so `nc -u` or `nmap` often say "open" when nobody answers. Ask for the time instead:

```bash
# Linux. Doesn't change the clock
sudo chronyd -Q 'server 10.0.0.11 iburst'

# Do requests go out, and do answers come back?
sudo tcpdump -ni any udp port 123
```

```powershell
w32tm /stripchart /computer:10.0.0.11 /samples:3 /dataonly
```

| You see | Meaning |
|---|---|
| Requests, no answers | A firewall, or the server doesn't allow this client |
| Answers, but the source stays at `?` | The server isn't synchronized itself |
| Works now and then | Several paths, and one of them blocks |

!!! warning "Never offer time to the whole internet by accident"
    An open time server gets used for attacks on others. Limit it in the firewall **and** in chrony.

## Sources

- [chrony FAQ](https://chrony-project.org/faq.html)
- [RFC 8633: NTP best practices](https://www.rfc-editor.org/rfc/rfc8633)
- [RFC 8915: Network Time Security](https://www.rfc-editor.org/rfc/rfc8915)

## See also

- [Sources](../sources/index.md)
- [Sync state](../sync-state/index.md)
