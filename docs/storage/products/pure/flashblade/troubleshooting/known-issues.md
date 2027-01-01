---
description: "FlashBlade known issues: release notes and bulletins on Everpure's support site."
tags:
  - troubleshooting
  - flashblade
  - pure-storage
  - known-issues

---
# FlashBlade — Known Issues

<div class="kb-summary">
Where to find FlashBlade known issues: release notes for each Purity//FB version, Everpure security bulletins (for example FlashBlade object store and authentication fixes) and field bulletins.

*Applies to: Everpure (formerly Pure Storage) FlashBlade, Purity//FB 4.x (documented through 4.8.6; management REST API 2.x)*
</div>

## Before you begin

<!-- b1-fb -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashBlade REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FB user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_v: "Your version"
n_r: "Release notes"
n_b: "Security bulletins"
n_v -> n_r
n_v -> n_b
```

## Where to Look

| Source | Covers |
|---|---|
| Release notes | Fixed and known issues per Purity//FB version |
| Security bulletins | For example FlashBlade object store, SMB/Kerberos and snapshot scheduler issues |
| Field bulletins | Issues Everpure tells all customers about |

```bash
curl -s --cacert fb-ca.pem -H "x-auth-token: $FB_SESSION" https://fb01.example.local/api/2.31/arrays | jq '.items[] | .version'
```

```text title="What to look for"
Your Purity//FB version, to compare with release notes and bulletins.
```

## Verify

- Your version isn't affected by an open bulletin

---

## See also

- [Pure Storage FlashBlade — Common Issues](../common-issues/)
- [Pure Storage FlashArray — Known Issues](../../flasharray/troubleshooting/known-issues.md)
