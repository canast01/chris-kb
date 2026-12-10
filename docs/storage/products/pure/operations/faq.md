---
description: "Everpure storage FAQ."
tags:
  - pure
  - faq
  - operations

---
# Everpure Storage — FAQ

<div class="kb-summary">
Common questions across Everpure storage: the new company name, which product does what, where versions and alerts are shown, and where each topic lives in this knowledge base.

*Applies to: Everpure (formerly Pure Storage) FlashArray, FlashBlade and Pure1*
</div>

## Answers

<!-- b1-ps -->
These shared pages point to the product sections, which were rewritten from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official REST API specifications. Nothing was run on a real system.

```mermaid
flowchart LR
    Q["Question"] --> F["This FAQ"] --> S["Product section"]
```

## Answers

### Is Pure Storage now Everpure?

Yes. Documentation is at [support.everpuredata.com](https://support.everpuredata.com); product names
such as FlashArray, FlashBlade and Pure1 stay the same.

### Where do I see every array's version?

Pure1 Manage, or the Pure1 API (`get_arrays`, field `version`) ([Pure1 Scripts](../pure1/scripts/index.md)).

### Where are block, file and object covered?

Block and file on [FlashArray](../flasharray/index.md); file and object on [FlashBlade](../flashblade/index.md).

### Where are subscriptions covered?

[Evergreen](../evergreen/index.md) and [Evergreen//One](../evergreen-one/index.md).
