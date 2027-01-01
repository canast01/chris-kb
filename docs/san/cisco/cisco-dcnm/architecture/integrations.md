---
tags:
  - architecture
  - san
description: "What Cisco DCNM is connected to, and what to move to the switches or to Nexus Dashboard."
---
# Cisco DCNM — Integrations

<div class="kb-summary">
What DCNM is connected to, and what has to move before you switch it off.

*Applies to: Cisco DCNM 11.5 (no longer supported) with MDS switches*
</div>

!!! danger "DCNM is no longer supported"
    Cisco ended support for DCNM 11.5 on **30 April 2026**. There are no more security fixes. Plan the move to [Nexus Dashboard](../../nexus-dashboard/index.md).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

u: "Administrators"
l: "Central login"
d: "DCNM"
s: "MDS switches"
g: "Log server"
u -> d
d -> l: "checks the user"
d -> s: "SSH, SNMP"
s -> g: "logs"
```

## The Connections

| Connected to | How | When you replace DCNM |
|---|---|---|
| MDS switches | SSH and SNMP version 3 | Add the new system. Then delete the user that DCNM used |
| Central login | LDAP, RADIUS or TACACS+ | Set it up again on Nexus Dashboard |
| Log server | The **switches** send their logs straight there | Nothing to do |
| Mail | For alarms | Set it up again, and send a test |
| Scripts | REST API | The addresses change. Test each script |

## Send Logs from the Switches

Don't send them through DCNM. If it's down, you lose the logs. On each switch:

```text
configure terminal
  logging server <log_server> 5
end
show logging server
copy running-config startup-config
```

`5` means *notifications* and everything more important. From NX-OS 9.2(1), add `secure` to encrypt the logs. The switch must then trust the certificate of the log server.

## See also

- [Cisco DCNM — How It Works](how-it-works.md)
- [Cisco DCNM — Ports](ports.md)
- [Cisco MDS — Integrations](../../mds/architecture/integrations.md)
