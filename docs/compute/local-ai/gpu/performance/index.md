---
tags:
  - gpu
  - ai
  - local-ai
description: "Find out what limits a GPU workload, such as data loading, memory or cooling, then fix that one thing and measure again."
---
# GPU Performance Tuning

<div class="kb-summary">
Find what limits the speed, fix that one thing, and measure again.

*Applies to: NVIDIA data center and RTX GPUs on Linux*
</div>

```d2
direction: down
a: "Measure"
q: "Is the GPU busy?" {shape: diamond}
b: "Fix what feeds it:\ndata, CPU, network"
c: "Is it held back?\nHeat or power"
d: "Tune the program"
e: "Measure again"
a -> q
q -> b: "No"
q -> c: "Yes"
c -> d: "No"
b -> e
d -> e
```

!!! note "What was checked"
    The facts come from the [NVIDIA](https://docs.nvidia.com/datacenter/tesla/) documentation, read in December 2026. Nothing here was run on a production server.


The PyTorch parts follow the [PyTorch documentation](https://docs.pytorch.org/docs/stable/).

## Before you begin

- **Access:** an account that can run the program. Changing power limits needs root
- **Changes:** change one thing at a time, and write down the result
- **Names:** replace anything in `<angle_brackets>` with your own value

## 1. Measure First

Write down a number that matters to users: tokens per second, or time for one training step. Then watch the card while the program runs:

```bash
nvidia-smi dmon -s puc -d 1
```

| You see | Likely cause |
|---|---|
| `sm` goes up and down, with gaps | The GPU waits for data or for the CPU |
| `sm` is high, and the power is low | Many small tasks, or it waits for memory |
| `sm` is high, and the power is near the limit | It works hard. Now tune the program |
| The clock drops under load | Heat or power. See [The GPU is slow](../troubleshooting/index.md#the-gpu-is-slow) |

## 2. Feed the GPU

For training with PyTorch, the data is often the slow part:

```python
loader = DataLoader(
    dataset,
    batch_size=32,
    num_workers=8,
    pin_memory=True,
    persistent_workers=True,
)
for x, y in loader:
    x = x.to("cuda", non_blocking=True)
    y = y.to("cuda", non_blocking=True)
```

Try different values for `num_workers`. More isn't always faster. Put the data on a local SSD if you can.

## 3. Find the Slow Part

```python
from torch.profiler import ProfilerActivity, profile

with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as prof:
    model(x)
print(prof.key_averages().table(sort_by="cuda_time_total", row_limit=15))
```

Run the model a few times before you measure, because the first run is slower. If you measure time yourself, call `torch.cuda.synchronize()` before you read the clock. The GPU works in the background, so your numbers are wrong without it.

## 4. Use Mixed Precision

BF16 uses half the memory of FP32 for most steps, and is usually faster. It works on Ampere cards and newer:

```python
for x, y in loader:
    optimizer.zero_grad(set_to_none=True)
    with torch.autocast(device_type="cuda", dtype=torch.bfloat16):
        loss = loss_fn(model(x.to("cuda")), y.to("cuda"))
    loss.backward()
    optimizer.step()
```

With FP16 on older cards, you also need `torch.amp.GradScaler("cuda")`. The old names under `torch.cuda.amp` are deprecated.

Also try `torch.compile(model)`. The first steps are slower, and the rest may be faster.

## 5. Batch Size

A larger batch uses the GPU better, until the memory is full. Test with a **full training step**. A test without the backward pass shows a batch size that's too large.

If you serve a model, a larger batch helps the total, but each user may wait longer. Decide which one matters.

## 6. More Than One GPU

```bash
nvidia-smi topo -m
nvidia-smi nvlink --status
torchrun --standalone --nproc-per-node=<number_of_gpus> train.py
```

Compare the speed with one card. If two cards aren't much faster, the time goes into sending data between them.

If it hangs or is slow, `NCCL_DEBUG=INFO` shows which connection it uses. Use the other `NCCL_` settings only to find a problem, and remove them afterwards. Forced values can make it slower on other servers. See [NCCL's settings](https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/env.html).

To measure the connections themselves, use [nvbandwidth](https://github.com/NVIDIA/nvbandwidth). It replaces `bandwidthTest`, which NVIDIA removed.

## Save Power

A lower limit often costs only a little speed. See what's allowed, then try it:

```bash
nvidia-smi -q -d POWER
nvidia-smi -i 0 -pl <watts>
```

It goes back to the default after a restart.

## Verify

- The number from step 1 is better, in three runs
- The results of the model are still right
- You wrote down the settings, the driver and the versions

## See also

- [Monitoring](../monitoring/index.md)
- [Sizing](../sizing/index.md)
- [Test Ollama's speed](../../ollama/testing/index.md#measure-the-speed)
