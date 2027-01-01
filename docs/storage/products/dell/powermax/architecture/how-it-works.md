---
tags:
  - architecture
  - dell
description: "How PowerMax works: node pairs, shared cache, how a host gets its volumes, service levels, and SRDF copies to another site."
---
# Dell PowerMax — How It Works

<div class="kb-summary">
How PowerMax works: node pairs, shared cache, how a host gets its volumes, service levels, and SRDF copies to another site.

*Applies to: PowerMax 2500 / 8500*
</div>

All nodes of a PowerMax work at the same time. There is no "main" controller:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
h: "Hosts"
n: "Node pair: 2 nodes,\neach with its own cache"
f: "Dynamic Fabric: joins all\nnodes and all drives"
m: "Flash drives" {shape: cylinder}
r: "PowerMax at\nanother site"
h -> n
n -> f
f -> m
n -> r: "SRDF"
```

| Part | What it does |
|---|---|
| Node pair | Two nodes that protect each other. The 2500 has 1 or 2 pairs, the 8500 has 1 to 8 |
| Cache | Fast memory. New writes are kept **twice**, one copy in each node of a pair |
| Dynamic Fabric | The network inside. Every node reaches every drive |
| DME | The box with up to 48 drives |
| Flexible RAID | Spreads data and protection over many drives |

**Older words:** older models have *engines* with *directors*. Scripts and Dell's guides still use *director* for the ports. FA is a host port, RF or RE is an SRDF port.

Facts on this page come from Dell's [data sheet](https://www.delltechnologies.com/assetlink/doc/en-us/powermax-2500-8500-spec-sheet-en-dl1li2k-original.pdf) and its guides, read through search results. Nothing was run on a real array.

## Writing and Reading

1. A host writes. The data goes into the cache of **both nodes** of a pair.
2. The host gets its answer. **It doesn't wait for the drives.**
3. Later, the array compresses the data and writes it to the drives.

A read comes from the cache if the data is there. Otherwise it comes from the drives.

**When the power fails,** batteries keep the nodes on until the cache is saved to flash modules inside them (*vault*). When power is back, the array loads it again. So start-up takes longer than normal.

## How a Host Gets a Volume

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
i: "Initiator group:\nthe host's ports"
p: "Port group:\nports of the array"
s: "Storage group:\nthe volumes"
v: "Masking view"
o: "The host sees\nthe volumes"
i -> v
p -> v
s -> v
v -> o
```

**If one of the three is missing, the host sees nothing**, even when the zoning is right.

| Word | What it means |
|---|---|
| TDEV | A volume. It's *thin*: it only takes space when data is written |
| SRP | The pool with all drives. Most arrays have one |
| Service level | How important the volumes of a storage group are |

Connect each host to ports on **different nodes**, over two separate networks. Then a broken node, cable or switch doesn't stop it. The host needs software for several paths, such as PowerPath, or the one in its system.

It speaks Fibre Channel, iSCSI, NVMe over FC, NVMe over TCP, and FICON for mainframes. Check [the ports](ports.md).

## Service Levels

| Level | Response time it aims for |
|---|---|
| Diamond | 0.6 ms |
| Platinum | 0.8 ms |
| Gold | 1 ms |
| Silver | 3.6 ms |
| Bronze | 7.2 ms |
| Optimized | No aim |

When the array is very busy, it **slows down the lower levels** to keep the higher ones fast. **Silver and Bronze are always held back**, even when the array has nothing to do. So don't give them to a system that needs speed. The times are aims, not promises.

## Copies to Another Site: SRDF

The first side is called **R1**, the copy is **R2**.

| Mode | How it works | If the first site is lost | Distance |
|---|---|---|---|
| SRDF/S | The host waits until R2 has the data | Normally nothing is lost, while the pair is `Synchronized` | Up to about 200 km. Distance makes every write slower |
| SRDF/A | The host doesn't wait. Data goes in groups, called *cycles* | The last seconds are lost. Dell says at most two cycles, if all runs normally | Any |
| SRDF/Metro | Hosts use **both** sides at the same time. A *witness* decides who goes on when the link breaks | The other side goes on | Up to about 200 km, best under 5 ms there and back |

SRDF/Star joins three sites: one near with SRDF/S and one far away with SRDF/A.

- **A copy isn't a backup.** If someone deletes data on R1, it's deleted on R2 too.
- **When the link is down,** R2 gets old. Check the state before you trust it.

!!! danger "Never run an SRDF command just from this page"
    A wrong one can overwrite your newest data. First read the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

More: [SRDF/S](../../srdf-s/architecture/how-it-works.md) and [SRDF/A](../../srdf-a/architecture/how-it-works.md).

## Snapshots: SnapVX

A snapshot keeps the state of a storage group at one moment. It's ready at once, and only takes space for what changes later. To look inside, link it to **other** volumes. A restore overwrites the original volumes, so check the name and time twice.

**Snapshots are lost with the array.** Keep a backup somewhere else too.

## Managing It

| Tool | What it is |
|---|---|
| Unisphere | In the browser. It also has a REST API for scripts |
| Solutions Enabler | Commands that start with `sym`, such as `symcfg` for the array, `symsg` for storage groups and `symaccess` for masking views |

See the [CLI Reference](../operations/cli-reference.md).

## See also

- [Design Standards](design-standards.md)
- [Integrations](integrations.md)
- [Deploy](../deploy/index.md)
- [Common Issues](../troubleshooting/common-issues.md)
