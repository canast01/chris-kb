---
tags:
  - troubleshooting
  - cisco-dcnm
  - san
  - known-issues
description: "The known limits of running Cisco DCNM after support ended, and where to read the last bug lists for 11.5."
---
# Cisco DCNM — Known Issues and Error Codes

<div class="kb-summary">
The known limits of running DCNM after support ended, and where to find its last bug lists.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
a: "Note the message and the version"
q: "Is it in Cisco's 11.5 notes?" {shape: diamond}
w: "Use the workaround, if there is one"
n: "No new fix will come"
m: "Move to Nexus Dashboard"
a -> q
q -> w: "Yes"
q -> n: "No"
w -> m
n -> m
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **Cisco won't fix DCNM problems or release security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md).

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.5 guides and its end-of-life notice. Nothing here was run on a real DCNM server.

## Before you begin

Find your exact version in the web page, and copy the exact message.

## Limits to Plan For

| Issue | What it means for you |
|---|---|
| **No more fixes** | Cisco's last date for fixes was April 17, 2025. Newer bugs and security holes stay open |
| **No support cases** | They ended on April 30, 2026 |
| **There's no DCNM 12** | Version 12 is NDFC, which runs on Nexus Dashboard. You move your data to a new cluster |
| **Only 11.5(4) can move to 4.1** | Cisco's guide for Nexus Dashboard 4.1 starts from 11.5(4) |
| **The backup needs its key** | Without the encryption key, you can't restore it |

## Lower the Risk Until You Move

- Allow access to DCNM only from your management network
- Keep a recent backup, on another system
- Use an account for DCNM on the switches that has only the access it needs
- Don't use it for anything new

## Find Known Bugs

Cisco lists old bugs in the [DCNM 11.5 release notes](https://www.cisco.com/c/en/us/support/cloud-systems-management/prime-data-center-network-manager/products-release-notes-list.html) and the [Bug Search Tool](https://bst.cloudapps.cisco.com/bugsearch). You need a Cisco login for the tool.

## See also

- [Cisco DCNM — Common Issues](common-issues.md)
- [Cisco DCNM — Release Notes](../release-notes.md)
- [Nexus Dashboard — Known Issues](../../nexus-dashboard/troubleshooting/known-issues.md)
