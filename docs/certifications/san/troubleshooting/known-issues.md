---
tags:
  - certification
  - san
description: "Problems with SAN study material: retired exams, wrong facts in practice tests, and labs that can't do Fibre Channel."
---
# SAN Certifications — Known Issues

<div class="kb-summary">
What goes wrong while you study for a SAN exam.

*Applies to: Fibre Channel in general, Brocade Fabric OS and Cisco MDS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Book, test and\nvendor disagree?"
v: "Trust the vendor's guide\nfor YOUR version"
l: "Still not clear?\nTry it in a lab"
q -> v -> l
```

!!! danger "Never practise on the production SAN"
    One wrong zoning command can cut **every** server off from its disks. A maintenance window doesn't make it a lab.

## Study material

| Problem | Do |
|---|---|
| The exam doesn't exist any more | Look for the exam on the **vendor's** page before you pay |
| A practice test contradicts the guide | Trust the guide |
| A site sells "real" exam questions | Don't use it. The answers are often wrong, and you can lose your certification |
| Notes mix Fibre Channel and FCoE | FCoE carries Fibre Channel over Ethernet. Learn them separately |

## Labs

| Problem | Do |
|---|---|
| Network simulators normally can't do Fibre Channel | Use old switches, or a lab from the vendor or a training company |
| Brocade zoning is gone after a restart | You didn't save it: `cfgsave`. `cfgenable` saves it too |
| Cisco settings are gone after a restart | `copy running-config startup-config` |
| The lab has old DCNM | It has no support since April 2026. Learn the ideas, and use newer tools at work |

## Wrong facts that are repeated often

| Wrong | Right |
|---|---|
| Without an active zone set, everybody sees everybody | The [default zone](../zoning/index.md#when-no-zone-set-is-active) decides |
| FF:FF:FB is the configuration server | It's the time server |
| FSPF elects the principal switch | FSPF finds the shortest way. The election is a separate step |
| Brocade can't route between fabrics | It can, with Integrated Routing |

## See also

- [SAN Troubleshooting](index.md)
- [Fabric OS — Known Issues](../../../san/brocade/fabric-os/troubleshooting/known-issues.md)
- [Cisco MDS — Known Issues](../../../san/cisco/mds/troubleshooting/known-issues.md)
