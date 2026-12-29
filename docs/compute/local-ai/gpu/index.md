---
tags:
  - gpu
  - ai
  - local-ai
description: "NVIDIA GPUs for AI work: choose a card, install the driver, watch its health, find what limits the speed, and fix problems."
---
# GPU Workloads

<div class="kb-summary">
Choose, set up, watch and fix NVIDIA GPUs for AI work.

*Applies to: NVIDIA data center and RTX GPUs on Linux*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="sizing/"><strong>Sizing</strong><span>How much memory you need, and which card has it.</span></a>
<a class="kb-card" href="drivers/"><strong>Drivers</strong><span>Install and update the driver, also for containers.</span></a>
<a class="kb-card" href="monitoring/"><strong>Monitoring</strong><span>What to watch, and when to send an alert.</span></a>
<a class="kb-card" href="performance/"><strong>Performance</strong><span>Find what limits the speed before you change anything.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>GPU not found, out of memory, too hot, and Xid errors.</span></a>
</div>

```d2
direction: down
app: "Your program"
fw: "PyTorch or Ollama\n(brings its own CUDA files)"
drv: "NVIDIA driver"
gpu: "GPU"
app -> fw -> drv -> gpu
```

## What You Should Know First

- **The driver is the part you install on the server.** PyTorch and Ollama bring their own CUDA files. You need the CUDA toolkit only to build software
- **A newer driver runs older CUDA programs.** So keep the driver up to date, on a [branch with long support](drivers/index.md#choose-a-driver)
- **Memory is the hard limit.** If a model doesn't fit, it fails or gets very slow
- **`CUDA Version` in `nvidia-smi` isn't what's installed.** It's the newest version that the driver supports

## A Quick Look

```bash
nvidia-smi
nvidia-smi -L
nvidia-smi topo -m
```

The first shows the driver, memory, temperature and programs. The second lists the cards, and the third shows how they're connected.

## See also

- [Ollama](../ollama/index.md)
- [Known issues](troubleshooting/known-issues.md)
