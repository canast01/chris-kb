---
tags:
  - san
  - learning-path
description: "Learn Cisco MDS in five steps: Fibre Channel basics, VSANs and zones, reading a switch, making safe changes, and fixing problems."
---
# Cisco MDS — Learning Path

<div class="kb-summary">
Learn Cisco MDS in five steps, without touching a production switch.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: right
a: "1\nBasics"
b: "2\nRead a\nswitch"
c: "3\nZones"
d: "4\nChanges"
e: "5\nProblems"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.


## Step 1: Learn the Basics

Read [How It Works](../architecture/how-it-works.md). You're ready when you can explain:

- Why there are two separate fabrics
- What a VSAN is, and how it differs from a zone
- What a WWPN is

## Step 2: Read a Switch

Ask for a login that can only read. Then run these on a test switch:

```text
show version
show module
show interface brief
show vsan
show flogi database
show zoneset active
```

**Try it:** choose one host. Find its port, its VSAN, its zone, and the storage that it can reach.

## Step 3: Learn Zones

Read [Add a Zone](../operations/procedures.md#add-a-zone). You're ready when you can explain:

- The difference between the full zoneset and the **active** one
- What `zone commit` does, and whose changes it applies
- Why a wrong zoneset name can cut off every host

## Step 4: Make Changes on a Test Switch

1. Create a VSAN, and put an unused port in it
2. Add two device aliases
3. Make a zone and activate it
4. Take a backup. Then remove the zone, and put it back
5. Restart the switch. What was lost, and why?

## Step 5: Fix Problems

Work through [Common Issues](../troubleshooting/common-issues.md). On the test switch, cause each of these and find it with commands only:

- A host that's in the wrong VSAN
- A zone with a mistyped WWPN
- A link between switches that doesn't carry one VSAN

## You Can Work Alone When

- [ ] You check **both** fabrics before you change one
- [ ] You save the active zoning before each change
- [ ] You can put back an old zone
- [ ] You know which commands stop traffic
- [ ] You know when to call Cisco

## See also

- [How It Works](../architecture/how-it-works.md)
- [Command Reference](../operations/cli-reference.md)
- [FAQ](../operations/faq.md)
