---
description: "FlashArray FAQ from Everpure's public documentation."
tags:
  - pure-flasharray
  - faq
  - operations

---
# FlashArray — FAQ

<div class="kb-summary">
Answers to common FlashArray questions from Everpure's public documents: current Purity//FA and REST versions, upgrades, File Services, ActiveCluster limits, SafeMode, encryption and the FASP exam.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x (documented through 6.12.4, REST API 2.59)*
</div>

## Answers

<!-- b1-fa -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashArray REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FA user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_q: "Question"
n_f: "This FAQ"
n_g: "Everpure guide"
n_q -> n_f
n_f -> n_g
```

## Answers

### What's the newest Purity//FA in Everpure's public table?

6.12.4, with REST API 2.59.

### How should I upgrade?

From Pure1 (self-service), or on the array with `puresw`
([Install and Upgrade](install-upgrade.md)).

### Do I need to turn on File Services?

Not on Purity//FA 6.8.2 or later on compatible arrays.

### How far apart can ActiveCluster arrays be?

Up to 11 ms round-trip time; beyond that, use async.

### Is data encrypted?

Yes, AES-256 at rest, FIPS 140-2 and 140-3 validated.

### What does SafeMode do?

Makes snapshots immutable until the eradication timer passes.

### Is Pure Storage now Everpure?

Yes; documentation moved to support.everpuredata.com.

### Which exam?

Everpure Certified FlashArray Storage Professional (FASP), written to Purity//FA 6.7
([Learning Path](../learning-path/index.md)).
