---
tags:
  - dell
description: "Version history and release notes for Dell PowerStore."
---
# Dell PowerStore — Release Notes

*Applies to: PowerStore. Check the matrix for your model.*

<div class="kb-summary">
Version history and release notes for Dell PowerStore.
</div>

![Release Notes](../../../../assets/powerstore-release-notes.svg)

## Version History

This is a selection from Dell's [PowerStoreOS matrix](https://www.dell.com/support/kbdoc/en-us/000175213), last changed on 20 November 2026.
**Check the live matrix before you choose a version.** PowerStore X doesn't support 3.5 or
later. Use the [upgrade steps](operations/install-upgrade.md) to check your path.

| Version | Build | Released | Notes |
|---|---|---|---|
| [5.1.0.0](https://www.dell.com/support/kbdoc/en-us/000175213) | 2798105 | 29 October 2026 | Newest listed |
| [5.0.0.2](https://www.dell.com/support/kbdoc/en-us/000175213) | 2789599 | 8 October 2026 | Check Note 9 in the matrix |
| [4.4.0.0](https://www.dell.com/support/kbdoc/en-us/000175213) | 2692403 | 25 March 2026 | Check Note 8 in the matrix |
| [4.3.1.3 LTS2026](https://www.dell.com/support/kbdoc/en-us/000175213) | 2800620 | 17 November 2026 | **Recommended**, except for PowerStore X |
| [4.3.0.0](https://www.dell.com/support/kbdoc/en-us/000175213) | 2611831 | 2 December 2025 | First 4.3 release |
| [4.1.0.7 LTS2025](https://www.dell.com/support/kbdoc/en-us/000175213) | 2800270 | 12 November 2026 | Newest 4.1 release listed |
| [3.6.1.5](https://www.dell.com/support/kbdoc/en-us/000175213) | 2456810 | 27 March 2025 | Check Note 1 in the matrix |
| [3.2.1.6](https://www.dell.com/support/kbdoc/en-us/000175213) | 2476179 | 17 April 2025 | **Recommended for PowerStore X** |

## Key Terminology

**Major Version**
: A release containing significant new features or architectural changes; may require additional planning and testing.

**Patch Release**
: A targeted fix release that addresses bugs or security issues within a major/minor version.

**EOL (End of Life)**
: Date after which the vendor no longer provides updates, security patches, or technical support.

**Upgrade Path**
: The supported sequence of versions a system must traverse to reach a target version (some versions cannot be skipped).

## Upgrade Path

Review the vendor's official upgrade documentation and compatibility matrix before beginning any version change. Validate that all dependent components (OS, drivers, integration plugins) support the target version. Perform upgrades in a staged approach: dev/test environment first, then production. Capture a snapshot or backup immediately prior to the upgrade window. After the upgrade, run post-validation health checks and confirm all services are operating normally.
