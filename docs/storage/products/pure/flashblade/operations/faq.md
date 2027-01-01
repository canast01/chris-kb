---
description: "FlashBlade FAQ from Everpure's public documentation."
tags:
  - pure-flashblade
  - faq
  - operations

---
# FlashBlade — FAQ

<div class="kb-summary">
Answers to common FlashBlade questions from Everpure's public documents: models, protocols, CLI naming, REST login, versions, and the FBSP exam.

*Applies to: Everpure (formerly Pure Storage) FlashBlade, Purity//FB 4.x (documented through 4.8.6; management REST API 2.x)*
</div>

## Answers

<!-- b1-fb -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashBlade REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FB user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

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

### Which models exist?

FlashBlade//S, FlashBlade//E and FlashBlade//EXA.

### Which protocols?

NFS, SMB and S3 on one platform.

### Is there a `purefb` command?

No. Commands are named by object, such as `purefs` and `purenetwork`.

### How do scripts log in?

`POST /api/login` with an `api-token` header; use the returned `x-auth-token`.

### What's the newest version in Everpure's public tables?

Purity//FB 4.8.6 (S3 API 2.6).

### Which exam?

FlashBlade Storage Professional (FBSP), written to Purity//FB 4.5.x
([Learning Path](../learning-path/index.md)).
