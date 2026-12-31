---
tags:
  - brocade
  - san
  - fabric-os
  - architecture
description: "Fabric OS design standards: two fabrics, names, zoning, links between switches, security and firmware."
---
# Fabric OS — Standards

<div class="kb-summary">
Rules for every Brocade switch, so that they all look and behave the same.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
n: "Names"
f: "Two fabrics,\nnever connected"
z: "One server port\nper zone"
s: "Security settings"
v: "Same firmware"
n -> f -> z -> s -> v
```

These are our recommendations, and not limits from Broadcom.

## Design

- [ ] Two fabrics that are **never** connected to each other
- [ ] Every server and every storage controller is in both
- [ ] A fixed **domain ID** for each switch, and none is used twice, also not in the other fabric
- [ ] At least two links between switches, on different port groups or blades
- [ ] The links between switches still have room when one of them fails

## Names

| What | Example |
|---|---|
| Switch | `site1-fabA-sw01` |
| Alias | `srv01_p1`, `array1_ctA_p1` |
| Zone | `z_srv01_p1_array1` |
| Zone configuration | `cfg_fabA` |

The name should show the **fabric**. Then nobody changes the wrong one.

## Security

| What | Standard | Check |
|---|---|---|
| Sign-in | Central directory, and one local account for emergencies | `aaaconfig --show` |
| Telnet | Blocked with an IP filter | `ipfilter --show` |
| SNMP | Version 3 only | `snmpconfig --show snmpv3` |
| Log of changes | On, and sent to a log server | `auditcfg --show` |
| Default zone | No access | `defzone --show` |

**Block telnet only when SSH works,** or you lock yourself out. The steps are in [Hardening](../security/hardening.md).

## Firmware

- The same version on all switches of a fabric, except during an update
- First the less important fabric. **Wait some days**, then the other one
- Look up the support dates of your model and version before you buy or plan

## See also

- [How It Works](how-it-works.md)
- [Hardening](../security/hardening.md)
- [Install and Upgrade](../operations/install-upgrade.md)
