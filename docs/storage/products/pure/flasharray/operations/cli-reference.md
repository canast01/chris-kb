---
description: "FlashArray CLI quick reference: commands confirmed in Everpure's public documentation."
tags:
  - operations
  - pure

---
# FlashArray — CLI Reference

<div class="kb-summary">
Purity//FA CLI commands that appear in Everpure's public documents, grouped by task. The full CLI reference needs a support login; on the array, add --help to any command.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x (documented through 6.12.4, REST API 2.59)*
</div>

## Before you begin

<!-- b1-fa -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashArray REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FA user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```mermaid
flowchart LR
    A["purearray"] --> V["purevol"] --> H["purehost"] --> P["purepgroup,<br/>purepod"]
```

- Earlier versions of this page listed commands we couldn't find in any Everpure document; this list
  only has commands shown in public Everpure guides and KB articles.

## Commands

| Task | Command |
|---|---|
| Array, space, controllers | `purearray list`, `purearray list --space`, `purearray list --controller` |
| Connected arrays | `purearray list --connect`, `purearray connect` |
| NTP, DNS | `purearray setattr --ntpserver`, `puredns setattr --nameservers` |
| Volumes | `purevol create --size`, `purevol list --space`, `purevol list --snap`, `purevol move` |
| Hosts | `purehost create --iqnlist / --wwnlist / --nqnlist`, `purehost connect --vol`, `purehost setattr --personality` |
| Protection groups | `purepgroup create`, `purevol add --pgroup`, `purepgroup snap --replicate-now` |
| Pods | `purepod create`, `purepod list`, `purepod promote`, `purepod demote --quiesce` |
| Directory | `pureds setattr`, `pureds role setattr`, `pureds enable`, `pureds test` |
| Health | `purealert list`, `purehw list`, `puredrive list`, `pureport list` |
| Users, audit | `pureadmin list --api-token`, `pureaudit list` |
| Logging | `purelog create --uri` |
| Software | `puresw list --catalog`, `puresw check start`, `puresw upgrade start` |

```bash
purevol list --space
```

```text title="What to look for"
Each volume with its size and space used. Use --help on any command for its options on your version.
```

---

## See also

- [FlashArray — Procedures](../procedures/)
- [FlashArray — Scripts](../scripts/)
- [FlashArray — Health Checks](../health-checks/)
