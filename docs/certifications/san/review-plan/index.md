---
tags:
  - certification
  - san
description: "A SAN study plan for eight weeks, with a warning about retired exams and safe ways to practise."
---
# SAN Certification Review Plan

<div class="kb-summary">
Check that the exam still exists. Then study for it in eight weeks.

*Applies to: Fibre Channel in general, Brocade Fabric OS and Cisco MDS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Does the exam\nstill exist?"
b: "Get its topic list"
c: "Study and lab"
d: "Practice test"
e: "Book it"
a -> b -> c -> d -> e
```

## Which exam?

| Exam | What we know |
|---|---|
| Cisco 300-625 (DCSAN) | **Retired on 19 April 2023**, according to training companies. Don't study for it |
| Brocade Certified Fabric Professional | We found only an older version, on sites that sell practice tests. Ask Broadcom what's available today |
| Dell and NetApp storage exams | They cover arrays, with some SAN. Names and codes change, so look at the vendor's page |

**No exam that fits?** The plan below is still worth it for your work.

## Eight weeks

| Week | Topic | You can |
|---|---|---|
| 1 | [Layers, ports, names](../fabric-concepts/index.md) | Explain WWPN, WWNN and FCID |
| 2 | Login and name server | Draw the login steps |
| 3 | [Zoning](../zoning/index.md) | Write a zone for both vendors |
| 4 | Two fabrics, links, domain IDs | Draw a SAN that survives a broken switch |
| 5 | Brocade | Find a server's port with `switchshow` and `nsshow` |
| 6 | Cisco MDS | Do the same with VSANs |
| 7 | [Troubleshooting](../troubleshooting/index.md) | Find a fault in the right order |
| 8 | Repeat what was weak | Explain it to someone |

## Where to practise

!!! danger "Never practise on the production SAN"
    One wrong zoning command can cut **every** server off from its disks. A maintenance window doesn't make it a lab.

| Lab | Good to know |
|---|---|
| Two old Fibre Channel switches | The best way to learn, and often cheap. Don't connect them to anything important |
| Lab from the vendor or a training company | Ask first which switches are in it |
| iSCSI in a VM lab | Good for LUNs and paths, but there's no Fibre Channel zoning |
| Production, **only looking** | With permission: `switchshow`, `cfgactvshow`, `show flogi database` |

## Read

- [Fabric OS](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os.html), from Broadcom
- [SNIA dictionary](https://www.snia.org/education/online-dictionary/term/well-known-address), for words that you don't know
- Our learning paths for [Fabric OS](../../../san/brocade/fabric-os/learning-path/index.md) and [Cisco MDS](../../../san/cisco/mds/learning-path/index.md)
