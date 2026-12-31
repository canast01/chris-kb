---
tags:
  - certification
  - san
description: "SAN practice notes: typical exam traps, numbers to know, and the same words in Brocade and Cisco."
---
# SAN Practice Notes

<div class="kb-summary">
Typical traps in questions, and at work.

*Applies to: Fibre Channel in general, Brocade Fabric OS and Cisco MDS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Question"
a: "Which step?\nlink, login, zoning, LUN"
b: "Which vendor?"
c: "Saved, or also\nactivated?"
q -> a -> b -> c
```

## Traps

| Question says | Think of |
|---|---|
| "The zone was changed, but nothing happens" | It wasn't activated |
| "A card was replaced, and the disk is gone" | New WWPN: change the zoning **and** the array |
| "Two switches were connected, and the link is isolated" | Same domain ID, or different zoning |
| "Most secure" | Hard zoning, and one server port per zone |
| "All servers slow, no errors on the storage" | A slow device or a full link between switches |

## Numbers

| What | Value |
|---|---|
| Length of a WWPN | 64 bits, shown as 16 characters |
| Length of an FCID | 24 bits: domain, area, port |
| Domain IDs | 1 to 239 |
| Most data in one frame | 2112 bytes |

Buffer credits have no single number to learn. They depend on the port, the speed and the **distance**.

## The same thing, two names

| | Brocade | Cisco MDS |
|---|---|---|
| Several fabrics in one switch | Virtual Fabric (logical switch) | VSAN |
| Links joined to one | Trunk | Port channel |
| Link that carries several fabrics | Extended ISL (XISL) | Trunk (TE_Port) |
| All zones together | Zone configuration (`cfg`) | Zone set |
| Activate | `cfgenable` | `zoneset activate`, and `zone commit` in enhanced mode |

**"Trunk" means two different things.** On Brocade it joins links. On Cisco it carries several VSANs.

## Your own notes

After each lab, write down:

- What I tried, and what I expected
- What happened, and why
- Where the vendor explains it

Don't write down real exam questions.
