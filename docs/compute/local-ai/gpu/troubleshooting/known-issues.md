---
tags:
  - troubleshooting
  - gpu
  - local-ai
  - known-issues
description: "Known NVIDIA GPU problems for AI work: dropped cards, old driver branches, removed tools, deprecated PyTorch names, and common messages."
---
# GPU / Local AI Inference — Known Issues and Error Codes

<div class="kb-summary">
Known GPU problems and changes, and what to do about each one.

*Applies to: NVIDIA data center and RTX GPUs on Linux*
</div>

```d2
direction: right
a: "Read the message"
b: "Find it here"
c: "Plan the change"
d: "Test again"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from the [NVIDIA](https://docs.nvidia.com/datacenter/tesla/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** get approval, agree on a time, and tell the people who use it
- **Names:** replace anything in `<angle_brackets>` with your own value

## Changes That Can Break Something

| Change | Who it affects | What to do |
|---|---|---|
| Driver 580 is the last one for Maxwell, Pascal and Volta | P4, P40, P100, V100, GTX 900 and 1000 | Stay on 580, with fixes until June 2028. Plan new cards |
| CUDA 13 doesn't build for these cards | The same | Use software built with CUDA 12 |
| NVIDIA's newest drivers have only the open kernel part | The same | Don't choose "newest" on a server with old cards |
| Branch 595 gets fixes until March 2027 | Servers on 595 | Move to 620, which gets them until September 2029 |
| DCGM 4 has new package names | Old install scripts | Use `datacenter-gpu-manager-4-cuda13`, or `cuda12` |
| `bandwidthTest` was removed from the CUDA samples | Old test scripts | Use [nvbandwidth](https://github.com/NVIDIA/nvbandwidth) |
| `torch.cuda.amp` is deprecated | Older PyTorch programs | Use `torch.amp` |
| `PYTORCH_CUDA_ALLOC_CONF` has a new name | PyTorch settings | Use `PYTORCH_ALLOC_CONF`. The old name still works |

Sources: [driver support](https://docs.nvidia.com/datacenter/tesla/drivers/latest/supported-drivers-and-cuda-toolkit-versions.html), [cards and drivers](https://docs.nvidia.com/datacenter/tesla/drivers/latest/cuda-toolkit-driver-and-architecture-matrix.html) and [PyTorch](https://docs.pytorch.org/docs/stable/amp.html).

## Messages

| Message | Why | What to do |
|---|---|---|
| `no kernel image is available for execution on the device` | This PyTorch wasn't built for your card. It's too new or too old for it | Install a version that supports the card. Don't change the CUDA toolkit |
| `Driver/library version mismatch` | The driver was updated, but the old one is still loaded | Restart the server |
| `CUDA out of memory` | The model, the context or the batch is too large | [Out of memory](index.md#out-of-memory) |
| `CUDA driver version is insufficient` | The driver is older than the program needs | [Update the driver](../drivers/index.md#update-the-driver) |
| `GPU has fallen off the bus` | The server lost the card. Often power, heat or hardware | [Xid errors](index.md#xid-errors) |

## Verify

- The message is gone after the fix, also after a restart
- Each server is on a branch that still gets fixes: `nvidia-smi --query-gpu=name,driver_version --format=csv`

## See also

- [Troubleshooting](index.md)
- [Ollama known issues](../../ollama/troubleshooting/known-issues.md)
- [Drivers](../drivers/index.md)
