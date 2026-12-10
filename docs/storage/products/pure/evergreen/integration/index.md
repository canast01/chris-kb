---
description: "Evergreen integration steps."
tags:
  - pure

---
# Evergreen — Integration Guide

<div class="kb-summary">
Bringing Evergreen data into your tools: register a Pure1 API application, install Everpure's Python client, and read support contracts and subscriptions on a schedule.

*Applies to: Everpure (formerly Pure Storage) Evergreen//Forever, Evergreen//Foundation and Evergreen//Flex subscriptions (program terms as published in 2026)*
</div>

## Steps

<!-- b1-eg -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen pages: the [Evergreen Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html), the [Evergreen//Forever subscription page](https://www.everpuredata.com/products/evergreen-staas/forever/subscriptions.html), Everpure's Evergreen//Flex FAQ, and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence. Nothing was run on a real system.

```mermaid
flowchart LR
    K["Pure1 API app"] --> C["py-pure-client"] --> R["Scheduled report"]
```

## Steps

1. Register a Pure1 API application ([Pure1 setup](../../pure1/deploy/index.md)).
2. `pip3 install py-pure-client`.
3. Run the contract report from [Scripts](../scripts/index.md) each month.
