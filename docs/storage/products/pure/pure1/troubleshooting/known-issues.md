---
description: "Pure1 known issues: where to look."
tags:
  - troubleshooting
  - pure1
  - pure-storage
  - known-issues

---
# Pure1 — Known Issues

<div class="kb-summary">
Where to find current Pure1 issues: Pure1 Manage release notes, Everpure security bulletins and support articles; the VM Analytics collector has its own release notes.

*Applies to: Everpure (formerly Pure Storage) Pure1 Manage, SaaS (public REST API 1.x, documented through 1.7)*
</div>

## Where to Look

<!-- b1-p1 -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com), the Everpure Certified Pure1 Professional exam objectives, the official Pure1 REST API 1.7 specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)) and Everpure's Python client ([py-pure-client](https://github.com/PureStorage-OpenConnect/py-pure-client)). Pure1 Manage screens change often; check the in-product help for your view. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_p: "Pure1"
n_r: "Release notes"
n_b: "Bulletins"
n_p -> n_r
n_p -> n_b
```

- Earlier versions of this page listed error codes we couldn't verify; they've been removed.

## Where to Look

| Source | Covers |
|---|---|
| Pure1 Manage release notes | Changes and fixes |
| [VM Analytics collector release notes](https://support.everpuredata.com/r/release-notes-for-vmware-solutions/pure1-vm-analytics-collector-version-300) | Collector requirements and changes |
| Everpure security bulletins | Security issues |

---

## See also

- [Pure Storage FlashArray — Known Issues](../../flasharray/troubleshooting/known-issues.md)
- [Pure Storage FlashBlade — Known Issues](../../flashblade/troubleshooting/known-issues.md)
