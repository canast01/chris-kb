---
description: "Evergreen Ever Modern controller upgrades."
tags:
  - pure

---
# Evergreen — Controller Upgrades (Ever Modern)

<div class="kb-summary">
Ever Modern controller and blade upgrades: delivered when you renew Evergreen for another 3 years (6 years for the //E family), planned with Everpure, and done without migrating data under the No Data Migrations guarantee.

*Applies to: Everpure (formerly Pure Storage) Evergreen//Forever, Evergreen//Foundation and Evergreen//Flex subscriptions (program terms as published in 2026)*
</div>

## Before you begin

<!-- b1-eg -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen pages: the [Evergreen Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html), the [Evergreen//Forever subscription page](https://www.everpuredata.com/products/evergreen-staas/forever/subscriptions.html), Everpure's Evergreen//Flex FAQ, and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence. Nothing was run on a real system.

```mermaid
flowchart LR
    R["Renew 3 years"] --> P["Plan with Everpure"] --> U["Controller upgrade"] --> V["Verify"]
```

- Earlier versions of this page used a `purecli` command and config file that don't exist; on
  FlashArray the commands are `purearray` and `purehw`.

## Steps

1. Renew the Evergreen subscription for another 3 years.
2. Plan the upgrade window with Everpure.
3. Everpure or a partner upgrades the controllers (FlashArray) or blades (FlashBlade).
4. Check the array afterwards ([FlashArray health checks](../../flasharray/operations/health-checks.md)).

```bash
purearray list
```

```text title="What to look for"
The array name and Purity//FA version after the upgrade.
```
