---
tags:
  - dell
description: "Secure Connect Gateway versions with their dates, how long they are supported, and what changed."
---
# Secure Connect Gateway — Release Notes

<div class="kb-summary">
Secure Connect Gateway versions with their dates, how long they are supported, and what changed.

*Applies to: Dell Secure Connect Gateway 5.x, Virtual Edition*
</div>

## Version History

| Version | Released | Good to know | Source |
|---|---|---|---|
| **5.38.00.14** | 2026-12-09 | The newest. Closes several [security holes](https://www.dell.com/support/kbdoc/en-us/000540846/dsa-2026-530-security-update-for-dell-secure-connect-gateway-virtual-edition-multiple-vulnerabilities) | [Dell](https://www.dell.com/support/manuals/en-us/secure-connect-gateway/scg_5.x_ve_dg/release-history?guid=guid-fc1f710d-96cb-4981-8a3b-2e6761e886c0&lang=en-us) |
| 5.36.00.16 | 2026-08-27 | **Servers can only be watched through iDRAC now.** Others are removed by the upgrade | [Dell](https://www.dell.com/support/manuals/en-us/secure-connect-gateway/scg_5.x_ve_ug/v5360016?guid=guid-cc1ce43f-8885-40a9-99b6-e015c925dced&lang=en-us) |
| 5.34.00.16 | 2026-03-10 | | as 5.38 |
| 5.32.00.20 | 2025-12-09 | | as 5.38 |
| 5.30.00.14 | 2025-06-24 | Older ones have a certificate that [ended on 25 April 2026](https://www.dell.com/support/kbdoc/en-us/000449256) (5.24 to 5.28) | as 5.38 |

Dell supports a version for **12 months, or until three newer ones exist**, whichever is longer. By that rule, **5.34 and newer** are supported on 31 December 2026. The next one, 5.40, is [planned for April 2027](https://www.dell.com/support/kbdoc/en-us/000203768).

## Upgrade Path

The gateway shows a banner when there's a new version. Take a snapshot of the VM first, then choose **Update now** there or on the *About* page.
