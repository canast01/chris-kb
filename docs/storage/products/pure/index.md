---
tags:
  - pure
description: "Everpure storage, formerly Pure Storage: FlashArray, FlashBlade, Evergreen subscriptions and Pure1, with the right page for each task."
---
# Everpure (Pure Storage)

<div class="kb-summary">
Pages for FlashArray, FlashBlade and Pure1. The company was called Pure Storage before.

*Applies to: Everpure (formerly Pure Storage) FlashArray, FlashBlade and Pure1*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="flasharray/">
  <strong>FlashArray</strong>
  <span>Block and file: snapshots, ActiveCluster, ActiveDR.</span>
</a>

<a class="kb-card" href="flashblade/">
  <strong>FlashBlade</strong>
  <span>Fast file and object storage.</span>
</a>

<a class="kb-card" href="pure1/">
  <strong>Pure1</strong>
  <span>See all systems in the cloud portal.</span>
</a>

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>Alerts, support cases and questions.</span>
</a>

<a class="kb-card" href="deploy/">
  <strong>Getting Started</strong>
  <span>Where to begin with a new system.</span>
</a>

<a class="kb-card" href="evergreen/">
  <strong>Evergreen</strong>
  <span>New controllers without moving data.</span>
</a>

<a class="kb-card" href="evergreen-one/">
  <strong>Evergreen//One</strong>
  <span>Pay for the storage you use.</span>
</a>

</div>

## FlashArray or FlashBlade?

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "What do you store?"
a: "VMs and databases"
b: "Many files, S3,\nanalytics, AI"
fa: "FlashArray"
fb: "FlashBlade"
q -> a -> fa
q -> b -> fb
```

**Names:** the company is now Everpure. Commands, addresses and older documents can still say *Pure*.

## See also

- [Release notes](release-notes.md)
- [FlashArray with Veeam and SafeMode](../../runbooks/flasharray-veeam-pure-protection.md)
