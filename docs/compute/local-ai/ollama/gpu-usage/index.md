---
tags:
  - ollama
  - ai
  - local-ai
description: "Check that Ollama uses the GPU, choose which GPU it uses, fit a model in memory, and set up AMD cards."
---
# Ollama GPU Acceleration

<div class="kb-summary">
Check that Ollama uses the GPU, and make a model fit.

*Applies to: Ollama on Linux, macOS and Windows*
</div>

```d2
direction: down
a: "Load a model"
q: "What does\nollama ps say?" {shape: diamond}
b: "Done"
c: "Make it smaller"
d: "Check the driver\nand the log"
a -> q
q -> b: "100% GPU"
q -> c: "CPU/GPU"
q -> d: "100% CPU"
```

!!! note "What was checked"
    The facts come from the [Ollama documentation](https://docs.ollama.com/), read in December 2026. Ollama changes often, so check there for your version. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** a new setting needs a restart of Ollama, and that stops running answers
- **Names:** replace anything in `<angle_brackets>` with your own value

## Is the GPU Used?

```bash
ollama run llama3.1:8b "Say hello."
ollama ps
```

Look at `PROCESSOR`. `100% GPU` is what you want. To see the memory on the card:

```bash
nvidia-smi
```

Not used at all? See [The GPU isn't found](../troubleshooting/index.md#the-gpu-isnt-found).

## What You Need

| Card | Driver |
|---|---|
| NVIDIA, most cards | 550 or newer |
| NVIDIA, older cards (Maxwell, Pascal) | 570 or newer. Driver 580 is the last one for them |
| AMD on Linux | ROCm 7. An older one can make Ollama fall back to the processor |
| Apple M-series | Nothing extra |

Ollama brings its own CUDA files. You need only the driver, and not the CUDA toolkit. For the full list, see [Ollama's GPU page](https://docs.ollama.com/gpu).

## Make a Model Fit

Try these in order, and look at `ollama ps` after each one:

1. **Unload other models:** `ollama stop <model>`.
2. **Use a shorter context.** This often saves the most. See [Set the context length](../models/index.md#set-the-context-length).
3. **Lower `OLLAMA_NUM_PARALLEL`.** Four requests at the same time need four times the context.
4. **Compress the context:** set `OLLAMA_KV_CACHE_TYPE=q8_0`. It halves that part of the memory with very little loss. It needs Flash Attention, which Ollama turns on by itself where it can.
5. **Use a smaller model,** or one with more compression.

## Choose the GPU

1. Find the IDs. They're safer than numbers, because the order can change:

    ```bash
    nvidia-smi -L
    ```

2. Set this for the Ollama service, and restart it:

    ```ini
    [Service]
    Environment="CUDA_VISIBLE_DEVICES=<gpu_uuid>"
    ```

For AMD, use `ROCR_VISIBLE_DEVICES`. To use only the processor, set the value to `-1`.

## More Than One GPU

If a model fits on one card, Ollama puts it there. If not, it spreads it over all of them. So two cards let you run a **larger** model, but don't make a small one twice as fast.

## AMD Cards

1. Install ROCm 7 with [AMD's guide](https://rocm.docs.amd.com/projects/install-on-linux/en/latest/).
2. Give Ollama access to the card, and restart it:

    ```bash
    usermod -aG render,video ollama
    systemctl restart ollama
    ```

The **`ollama`** user needs this, and not your own account.

If your card isn't on the list, `HSA_OVERRIDE_GFX_VERSION` may help. It's an experiment, so don't use it in production.

## Settings That Don't Exist

An older version of this page used environment settings to choose the number of GPU layers. Ollama has none for that. It works out the number by itself. You can still set `num_gpu` for one request or in a Modelfile, but a wrong number makes the model slow, or stops it from loading.

## Verify

- `ollama ps` shows `100% GPU` while your normal work runs
- `nvidia-smi` shows some free memory
- It still works after a restart of the server

## See also

- [Drivers](../../gpu/drivers/index.md)
- [Models](../models/index.md)
- [Troubleshooting](../troubleshooting/index.md)
