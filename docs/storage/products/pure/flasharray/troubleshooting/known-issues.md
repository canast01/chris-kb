---
description: "FlashArray known issues: release notes, security bulletins and field bulletins, from Everpure's public documentation."
tags:
  - troubleshooting
  - flasharray
  - pure-storage
  - known-issues

---
# FlashArray — Known Issues

<div class="kb-summary">
Where to find FlashArray known issues: the release notes for each Purity//FA version, Everpure security bulletins (for example SafeMode and privilege escalation fixes) and field bulletins, all on support.everpuredata.com.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x (documented through 6.12.4, REST API 2.59)*
</div>

## Before you begin

<!-- b1-fa -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashArray REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FA user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```mermaid
flowchart LR
    V["Your Purity//FA version"] --> R["Release notes"]
    V --> S["Security bulletins"]
    V --> F["Field bulletins"]
```

- Earlier versions of this page listed issues we couldn't match to an Everpure document; they've been
  replaced with where to look.

## Where to Look

| Source | What it covers |
|---|---|
| [Release notes](https://support.everpuredata.com/r/purityfa-rest-api/flasharray-rest-api-reference-guides) | Fixed and known issues per Purity//FA version |
| Security bulletins | Vulnerabilities and fixed versions, for example SafeMode retention lock and privilege escalation bulletins |
| Field bulletins | Issues Everpure tells all customers about |
| Alerts | Many alerts link to a KB article (`knowledge_base_url`) |

```bash
purearray list
```

```text title="What to look for"
The Purity//FA version, to compare with the release notes and bulletins.
```

## Verify

- Your version isn't affected by any open bulletin

---

## See also

- [Pure Storage FlashArray — Common Issues](../common-issues/)
- [Pure Storage FlashBlade — Known Issues](../../flashblade/troubleshooting/known-issues.md)
- [Pure1 — Known Issues](../../pure1/troubleshooting/known-issues.md)
