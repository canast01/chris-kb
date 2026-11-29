---
tags:
  - github-actions
description: "Dated GitHub Actions platform changes (runner images, Node runtime) and the latest self-hosted runner release."
---
# GitHub Actions — Release Notes

*Applies to: GitHub Actions*

<div class="kb-summary">
Version history and release notes for GitHub Actions.
</div>

![Release Notes](../../assets/github-actions-release-notes.svg)

## Version History

GitHub Actions is a hosted service without product version numbers; the rows below are dated platform changes and the latest self-hosted runner release, each with its source.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| `ubuntu-latest` → Ubuntu 26.04 | 2026-10-19 to 2026-11-19 | `ubuntu-latest` label migrated from Ubuntu 24.04 to Ubuntu 26.04 | [runner-images #14748](https://github.com/actions/runner-images/issues/14748) |
| macOS 14 images retired | 2026-11-02 | All macOS 14 (`macos-14`) images fully retired on GitHub Actions | [runner-images #13518](https://github.com/actions/runner-images/issues/13518) |
| Actions runner v2.338.2 | 2026-10-26 | Latest self-hosted runner release | [actions/runner releases](https://github.com/actions/runner/releases/tag/v2.338.2) |
| Node 20 removed | 2026-09-23 | Node 20 no longer available on runners; JavaScript actions run on Node 24; the `ACTIONS_ALLOW_USE_UNSECURE_NODE_VERSION` opt-out is gone | [GitHub changelog](https://github.blog/changelog/2026-09-23-node-20-is-no-longer-available-in-github-actions) |
| `windows-latest` → Windows Server 2025 + VS 2026 | 2026-06-08 to 2026-06-15 | `windows-latest` and `windows-2025` moved to the Visual Studio 2026 image | [runner-images #14017](https://github.com/actions/runner-images/issues/14017) |
| `windows-latest` → Windows Server 2025 | 2025-09-02 to 2025-09-30 | `windows-latest` label migrated to Windows Server 2025 | [runner-images #12677](https://github.com/actions/runner-images/issues/12677) |
| Ubuntu 20.04 image retired | 2025-04-15 | `ubuntu-20.04` fully unsupported (deprecation began 2025-02-01) | [runner-images #11101](https://github.com/actions/runner-images/issues/11101) |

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
