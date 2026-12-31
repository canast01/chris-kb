---
tags:
  - certification
  - san
description: "Fibre Channel basics: layers, port types, WWPN and WWNN, addresses, domain IDs and the login steps."
---
# SAN Fabric Concepts

<div class="kb-summary">
The words and steps that everything else in a SAN builds on.

*Applies to: Fibre Channel in general, Brocade Fabric OS and Cisco MDS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
h: "Server port"
s: "Switch"
n: "Name server\n(in the switch)"
d: "Storage port"
h -> s: "1. FLOGI: log in,\nget an address"
h -> n: "2. Who may I see?"
h -> d: "3. PLOGI and PRLI:\nstart talking"
```

## Login, step by step

1. **FLOGI:** the port logs in to the fabric, and gets an address (FCID).
2. **Register:** the port tells the name server who it is, and asks which storage ports it may see. Zoning decides the answer.
3. **PLOGI:** the port logs in to the storage port.
4. **PRLI:** both agree on what they speak, for example SCSI or NVMe.

**This order is also the order for troubleshooting.** No FLOGI is a problem of cable, SFP or port. FLOGI but no PLOGI is often zoning.

## Names and addresses

| Name | What | Changes? |
|---|---|---|
| WWPN | Name of one **port**. Use it for zoning and LUN masking | No, but a new card has new ones |
| WWNN | Name of the whole device or card | No |
| FCID | Address of 24 bits, given by the switch at login | Yes, for example after a move |

A card with two ports has two WWPNs. The FCID has three parts of 8 bits: **domain** (the switch), **area** and **port**.

## Domain ID

- Each switch in a fabric needs its own number, from **1 to 239**
- One switch is the **principal switch**. It makes sure that each number is used once
- When two fabrics with the same number are joined, the link becomes **isolated**. Check this before you connect a switch

The switches elect the principal switch. That's a different step from **FSPF**, which finds the shortest way through the fabric.

## Port types

| Port | Where |
|---|---|
| N_Port | On the server or storage |
| F_Port | On the switch, to an N_Port |
| E_Port | On the switch, to another switch. The link is called an **ISL** |
| TE_Port | Cisco: an ISL that carries several VSANs |
| G_Port, U_Port | Brocade: not decided yet |

## Well-known addresses

| Address | Service |
|---|---|
| FF:FF:FE | Fabric login |
| FF:FF:FD | Fabric controller |
| FF:FF:FC | Name server |
| FF:FF:FB | **Time** server |
| FF:FF:FA | **Management** server |

## Layers

| Layer | For |
|---|---|
| FC-0 | Cables, light and SFPs |
| FC-1 | How bits are coded |
| FC-2 | Frames, and flow control with buffer credits |
| FC-3 | Common services, rarely used |
| FC-4 | What is carried: SCSI, NVMe or FICON |

## Check yourself

- [ ] I can draw the login steps without help
- [ ] I know why zoning uses the WWPN
- [ ] I can explain what happens when two switches have the same domain ID

Sources: [SNIA dictionary](https://www.snia.org/education/online-dictionary/term/well-known-address),
[IBM: addressing in Fibre Channel](https://www.redbooks.ibm.com/abstracts/tips0202.html).
