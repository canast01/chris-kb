---
tags:
  - networking
  - troubleshooting
search:
  boost: 1.5
description: "Find a network fault step by step: cable, address, route, name, port, certificate and packet size."
---
# Networking — Troubleshooting

<div class="kb-summary">
Something can't connect? Go through these steps in order. Stop at the first one that fails: that's where the fault is.

*Applies to: Linux, Windows and Cisco switches*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="network-connectivity/"><strong>Network Connectivity</strong><span>The same steps in more detail, with VLANs, routes and firewalls.</span></a>
<a class="kb-card" href="dns-resolution/"><strong>DNS Resolution Failures</strong><span>Names that don't resolve, or give the wrong address.</span></a>
<a class="kb-card" href="known-issues/"><strong>Known Issues</strong><span>Where to find known faults for each device.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

l: "1. Cable and link"
a: "2. Address and gateway"
n: "3. Name"
r: "4. Route"
p: "5. Port"
t: "6. Certificate"
m: "7. Packet size"
l -> a -> n -> r -> p -> t -> m
```


**Ask first:** is it one computer or many? Did it ever work? What changed?

## 1. Cable and Link

=== "Linux"

    ```bash
    ip -br link
    ethtool <interface>
    ip -s link show <interface>
    ```

=== "Windows"

    ```powershell
    Get-NetAdapter
    Get-NetAdapterStatistics
    ```

=== "Cisco switch"

    ```text
    show interface <interface>
    show interface <interface> transceiver
    ```

| You see | Likely cause |
|---|---|
| `Link detected: no` | Cable, module, or the switch port is off |
| `Duplex: Half`, or less speed than expected | Both sides must use the same setting. Automatic on both is best |
| Error numbers that go up | A bad cable or module |

## 2. Address and Gateway

=== "Linux"

    ```bash
    ip -br address
    ip route show default
    ping -c 4 <gateway>
    ip neigh show
    ```

=== "Windows"

    ```powershell
    Get-NetIPConfiguration
    Test-NetConnection <gateway>
    ```

- An address that starts with `169.254` means that **DHCP** didn't answer
- `FAILED` for the gateway in `ip neigh` often means the wrong VLAN

## 3. Name

=== "Linux"

    ```bash
    dig <name>
    dig @<dns_server> <name>
    dig -x <address>
    ```

=== "Windows"

    ```powershell
    Resolve-DnsName <name>
    Resolve-DnsName <name> -Server <dns_server>
    ```

Does it work with one server, but not with the other? Then the servers hold different data. See [DNS Resolution Failures](dns-resolution/index.md).

After a change, delete the old answer: `resolvectl flush-caches`, or `Clear-DnsClientCache` on Windows.

## 4. Route

```bash
ip route get <address>
mtr --report --report-cycles 100 <address>
```

On Windows: `tracert -d <address>`.

Loss at **one** stop in the middle is normal, because many routers answer slowly on purpose. It only counts if all later stops show it too.

## 5. Port

=== "Linux"

    ```bash
    nc -zv <host> <port>
    ```

=== "Windows"

    ```powershell
    Test-NetConnection <host> -Port <port>
    ```

| Answer | Meaning |
|---|---|
| Works | The network is fine. Look at the application |
| *Connection refused* | You reach the server, but nothing listens on this port |
| No answer, then a timeout | A firewall drops it, or there's no way back |

On the server, `ss -tlnp` shows what listens. If you see `127.0.0.1`, it only accepts connections from itself.

## 6. Certificate

```bash
openssl s_client -connect <host>:443 -servername <host> </dev/null
```

`Verify return code: 0 (ok)` is what you want. For the rest, see [TLS — Troubleshooting](../protocols/tls/troubleshooting/index.md).

## 7. Packet Size

Small things work, but big ones hang? Then the packet size (MTU) is wrong somewhere on the way.

| Test for | Linux | Windows |
|---|---|---|
| Normal, 1500 | `ping -M do -s 1472 <host>` | `ping -f -l 1472 <host>` |
| Jumbo frames, 9000 | `ping -M do -s 8972 <host>` | `ping -f -l 8972 <host>` |

## By Service

| Problem | Start here |
|---|---|
| Kerberos or domain login | The clocks: 5 minutes apart is too much. `timedatectl` or `w32tm /query /status` |
| LDAP | `ldapsearch -H ldaps://<dc> -x -b "" -s base`. See [LDAP](../protocols/ldap/index.md) |
| iSCSI | Port 3260, then `iscsiadm -m discovery -t sendtargets -p <address>`. See [iSCSI](../protocols/iscsi/index.md) |
| Fibre Channel | `show interface fc<slot>/<port>` on the switch. See [Fibre Channel](../protocols/fibre-channel/index.md) |
| Wrong time | `chronyc sources`. See [NTP](../protocols/ntp/index.md) |

## See also

- [Networking](../index.md)
- [External Connectivity](../external-connectivity/index.md)
