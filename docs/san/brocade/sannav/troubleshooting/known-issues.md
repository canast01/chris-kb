---
tags:
  - troubleshooting
  - sannav
  - brocade
  - san
  - known-issues
description: "SANnav limits and problems that Broadcom documents, with the fix for each, and where to find defects for your version."
---
# Brocade SANnav — Known Issues and Error Codes

<div class="kb-summary">
Limits and problems that Broadcom documents, the fix for each, and where to find faults in your version.

*Applies to: Brocade SANnav Management Portal 3.0*
</div>

```d2
direction: down
v: "Find your SANnav version"
r: "Read its release notes"
q: "Is your problem listed?" {shape: diamond}
fix: "Use the fix, or plan the update"
c: "Collect support files, open a case"
v -> r -> q
q -> fix: "Yes"
q -> c: "No"
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.0 and 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

Find your full version under **About SANnav**. Then read the release notes for it, such as the ones for [3.0.1](https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes).

## Limits to Know

| Limit | What it means |
|---|---|
| Fabric OS versions | SANnav 3.0.1 manages 8.2.3e2 up to 10.0.1x. **Update SANnav before you go past that** |
| Base license | A director can't be the seed switch, and directors stay unmonitored |
| Delay to the switches | Over 100 ms, SANnav is unpredictable |

## Problems That Broadcom Documents

| Problem | Fix |
|---|---|
| No performance data when SANnav logs in to a switch with an LDAP name | The same SNMP user name must also exist on the switch. Create it through a change |
| A replaced switch with the same IP address can't be managed | Check its login, version and HTTP or HTTPS setting. Then follow Broadcom's replacement steps |
| **Fabric already discovered**, but you can't see it | A deleted logical switch may still be listed |
| Time sync event | It often clears by itself. If it lasts a day or more, contact support |

## See also

- [SANnav — Common Issues](common-issues.md)
- [Fabric OS — Known Issues](../../fabric-os/troubleshooting/known-issues.md)
