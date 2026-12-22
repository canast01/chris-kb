---
tags:
  - networking
  - troubleshooting
search:
  boost: 1.5
description: "Find iSCSI problems step by step: network, port, discovery, login, LUN access and multipathing, with a jumbo frame test for each system."
---
# iSCSI Troubleshooting

<div class="kb-summary">
Start with the network and work up to the disk. If other paths still work, you have time, so change only one thing at a time.

*Applies to: Linux with open-iscsi · Windows Server · VMware ESXi*
</div>

## Before you begin

- **Is data at risk?** Check whether the disk still has a working path. If yes, leave that one alone.
- **Collect:** IQN, addresses on both sides, the exact error, and the time.
- **Don't log out or restart** to "try something". You could lose the last path and the logs.

---

## Find the step

```d2
direction: down

a: "Can you reach the storage\nfrom the right card?" {shape: diamond}
a1: "Address, VLAN,\ncable, MTU"
b: "Is port 3260 open?" {shape: diamond}
b1: "Firewall, or service\non the storage"
c: "Does the login work?" {shape: diamond}
c1: "IQN not allowed,\nor CHAP"
d: "Do you see the disk?" {shape: diamond}
d1: "Volume not assigned,\nor no rescan"
e: "Are all paths there?" {shape: diamond}
e1: "Second login\nor multipathing"
f: "Look at speed\nand counters"

a -> a1: "No"
a -> b: "Yes"
b -> b1: "No"
b -> c: "Yes"
c -> c1: "No"
c -> d: "Yes"
d -> d1: "No"
d -> e: "Yes"
e -> e1: "No"
e -> f: "Yes"
```

```bash
# Linux: use the address of the right card
ping -I 10.10.1.21 10.10.1.10
nc -zv -s 10.10.1.21 10.10.1.10 3260
sudo iscsiadm -m discovery -t sendtargets -p 10.10.1.10
sudo iscsiadm -m session -P 3
sudo multipath -ll

# ESXi
vmkping -I vmk1 10.10.1.10
nc -z 10.10.1.10 3260
```

```powershell
# Windows
Test-NetConnection 10.10.1.10 -Port 3260
Get-IscsiSession
```

---

## Test jumbo frames

If small requests work but large copies hang, this is the first thing to test. The options forbid splitting the packet.

```bash
ping -M do -s 8972 -I 10.10.1.21 10.10.1.10      # Linux
vmkping -I vmk1 -d -s 8972 10.10.1.10            # ESXi
```

```cmd
rem Windows
ping -f -l 8972 -S 10.10.1.21 10.10.1.10
```

8972 bytes plus 28 bytes of headers are 9000. If this fails but `-s 1472` works, one device on the way doesn't have jumbo frames. Correct it, or set **all** devices to 1500.

---

## Errors on Linux

| Message | Meaning | Do this |
|---|---|---|
| `No portals found` | Discovery got no answer | Address, port, service |
| `errno 111` or `Connection refused` | Nothing listens there | Wrong address, or the service is off |
| `errno 113` or `No route to host` | Network or firewall | Check VLAN, address and firewall |
| `login failed due to authorization failure` | CHAP or IQN is wrong | Compare both sides |
| `No records found` | This target isn't known yet | Run the discovery first |
| `session recovery timed out` | The path was gone longer than the timeout | Find the network problem |

---

## Logs

| System | Where |
|---|---|
| Linux | `journalctl -u iscsid -u multipathd`, `journalctl -k` |
| Windows | System log, sources `iScsiPrt` and `mpio` |
| ESXi | `/var/log/vmkernel.log`, `/var/log/vobd.log` |

---

## Slow storage

1. Compare the response time on the storage and on the server. If only the server is slow, it's the network.
2. Look for errors and drops: `ethtool -S <card>` and the counters on the switch.
3. Check that both paths carry data, and that no other traffic uses the network.
4. Follow the vendor's advice for flow control. Settings that differ between card and switch cause drops.

---

## Verify resolution

- [ ] Sessions exist from both cards, and all paths are active
- [ ] The jumbo frame test works on every path, if you use them
- [ ] The connection comes back after a restart
- [ ] No new errors in the log for an hour

---

## See also

- [Known Issues](known-issues.md)
- [Sessions](../sessions/index.md)
- [Multipathing](../multipathing/index.md)
