---
tags:
  - gpu
  - ai
  - local-ai
description: "Work out how much GPU memory a language model needs, for use and for training, and choose a card with enough memory and bandwidth."
---
# GPU Sizing for AI Workloads

<div class="kb-summary">
Work out how much GPU memory you need, then choose a card.

*Applies to: NVIDIA data center and RTX GPUs on Linux*
</div>

```d2
direction: down
a: "Size of the model"
b: "Add the context"
c: "Add users and\na safety margin"
q: "Fits on one card?" {shape: diamond}
d: "Choose that card"
e: "Smaller model,\nor more cards"
a -> b -> c -> q
q -> d: "Yes"
q -> e: "No"
```

!!! note "What was checked"
    The facts come from the [NVIDIA](https://docs.nvidia.com/datacenter/tesla/) documentation, read in December 2026. Nothing here was run on a production server.

## Step 1: The Model

Multiply the number of parameters by the size of each one:

| Format | Bytes for each parameter | 8 billion | 70 billion |
|---|---|---|---|
| FP16 or BF16 | 2 | 16 GB | 140 GB |
| 8 bits | 1 | 8 GB | 70 GB |
| 4 bits | About 0.6 | 5 GB | 43 GB |

4 bits takes a bit more than half a byte, because some parts are kept more exact.

## Step 2: The Context

The model also keeps notes about the text it reads. This is the **KV cache**, and it grows with the length of the text **and** the number of users:

```text
KV cache = 2 × layers × KV heads × head size × bytes × tokens × users
```

For Llama 3.1 8B: 32 layers, 8 KV heads, a head size of 128, and 2 bytes. That's 128 KB for each token:

| Tokens | 1 user | 8 users |
|---|---|---|
| 8,192 | 1 GB | 8 GB |
| 32,768 | 4 GB | 32 GB |
| 131,072 | 16 GB | 128 GB |

So with a long text, the context can need more memory than the model. The numbers are in the model's `config.json`. Some newer models use less, so measure too.

## Step 3: A Margin

Leave 10 to 20% free. Then test with your own model, and look at the real use:

```bash
nvidia-smi --query-gpu=memory.used,memory.total --format=csv
```

Some programs, such as vLLM, take almost all the memory at the start on purpose. For those, read their own log.

## Choose a Card

| Card | Memory | Bandwidth |
|---|---|---|
| L4 | 24 GB | 300 GB/s |
| L40S | 48 GB | 864 GB/s |
| A100 (80 GB, SXM) | 80 GB | 2,039 GB/s |
| RTX PRO 6000 Blackwell Server | 96 GB | 1,597 GB/s |
| H100 SXM | 80 GB | 3.35 TB/s |
| H200 | 141 GB | 4.8 TB/s |
| B200 | 180 GB | Up to 8 TB/s |
| B300 | 288 GB | Up to 8 TB/s |

The numbers are from NVIDIA's product pages.

- **Memory** decides which model fits
- **Bandwidth** decides how fast one user gets an answer

### How fast can it be?

For each new token, the GPU reads the whole model once. So for one user, the upper limit is:

```text
tokens per second = bandwidth ÷ size of the model
```

A 5 GB model on an L4: 300 ÷ 5 = 60 tokens per second **at most**. Real numbers are lower. With many users at once, the total is higher, because one read serves them all.

## Training Needs Much More

| Way of training | Memory for each parameter |
|---|---|
| Full training, mixed precision, Adam | About 16 to 18 bytes, plus working memory |
| LoRA | The model, plus a little |
| QLoRA | The model in 4 bits, plus a little |

So full training of an 8 billion model needs about 130 to 145 GB, before working memory. With QLoRA, it can fit on one 24 GB card. Most teams that only want to adapt a model should start there.

## More Than One Card

Check how they're connected:

```bash
nvidia-smi topo -m
```

`NV` means NVLink, which is fast. `PIX`, `PXB`, `PHB` and `SYS` go through the server, and `SYS` is the slowest.

- **The model fits on one card:** run a copy on each card. This is the simplest way to serve more users
- **It doesn't fit:** split it. This works best with NVLink, but one larger card is simpler and often faster

## In the Cloud

Check the current types and prices with your provider, because they change often: [AWS](https://aws.amazon.com/ec2/instance-types/), [Azure](https://learn.microsoft.com/azure/virtual-machines/sizes/overview) and [Google Cloud](https://cloud.google.com/compute/docs/gpus). Ask for the quota early. New accounts often have none for GPUs.

## Don't Forget the Server

- **Power:** an H100 SXM can use 700 W, and an L4 only 72 W
- **Cooling:** many server cards have no fan of their own
- **Support:** check that the server maker lists the card

## Verify

- You tested the real model, with your longest text and your number of users
- At least 10% of the memory stayed free
- The speed was good enough for your users

## See also

- [Choose an Ollama model](../../ollama/models/index.md)
- [Performance](../performance/index.md)
- [Drivers](../drivers/index.md)
