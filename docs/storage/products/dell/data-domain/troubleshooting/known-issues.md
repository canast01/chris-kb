---
tags:
  - troubleshooting
  - data-domain
  - dell
  - known-issues
description: "Data Domain limits and problems that backup vendors have documented."
---
# Dell Data Domain — Known Issues and Error Codes

<div class="kb-summary">
Limits and problems that backup vendors have documented for Data Domain.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Dell Data Domain — Known Issues and Error Codes](../../../../../assets/storage-dell-data-domain-troubleshooting-known-issues.svg)

## Documented by vendors

| Problem | What to do | Source |
|---|---|---|
| Veeam 13.2 jobs fail to start | Check that DD OS is between 7.9 and 8.9 | [Veeam 13.2 release notes](https://helpcenter.veeam.com/rn/veeam_backup_13_2_release_notes.html) |
| Veeam can't connect | Open TCP 111, 2049 and 2052, not just 2052 | [Veeam: ports](https://helpcenter.veeam.com/docs/vbr/userguide/used_ports.html) |
| Commvault retention lock doesn't work | Turn on retention lock for the MTree **before** Storage lock, and set the right limits | [Commvault: enabling WORM](https://documentation.commvault.com/11.44/software/enabling_worm.html) |
| DD9910, DD9410 or DD6410 can't run DD OS 7.13.1 | Use a newer supported version | [Dell KB 000081247](https://www.dell.com/support/kbdoc/en-us/000081247) |

## Removed from this page

The old error messages and fixes had no source. One said to check only TCP 2052 for DD Boost, which isn't enough. For DD OS bugs, read Dell's release notes for your exact version.

---

## See also

- [Data Domain — Common Issues](../common-issues/)
