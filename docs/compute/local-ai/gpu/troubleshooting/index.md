---
tags:
  - gpu
  - local-ai
  - troubleshooting
search:
  boost: 1.5
description: "Fix NVIDIA GPU problems: card not found, out of memory, slow or hot cards, Xid errors, and PyTorch that does not see the GPU."
---
# GPU Workload Troubleshooting

<div class="kb-summary">
Fix a GPU that is missing, full, slow or reporting errors.

*Applies to: NVIDIA data center and RTX GPUs on Linux*
</div>

```d2
direction: down
q: "What do you see?" {shape: diamond}
a: "The GPU isn't found"
b: "Out of memory"
c: "The GPU is slow"
d: "Xid errors"
q -> a: "nvidia-smi fails"
q -> b: "CUDA out of memory"
q -> c: "Low speed"
q -> d: "NVRM: Xid"
```

!!! note "What was checked"
    The facts come from the [NVIDIA](https://docs.nvidia.com/datacenter/tesla/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** most steps only read. Resetting a card or restarting the server stops all programs on it
- **Names:** replace anything in `<angle_brackets>` with your own value

## Start Here

```bash
nvidia-smi
journalctl -k -b | grep -iE "nvrm|xid"
```

Did something change? A new kernel or a new driver is the most common cause.

## The GPU Isn't Found

1. Does the server see the card?

    ```bash
    lspci | grep -i nvidia
    ```

    **Nothing?** Then it's the hardware, or the virtual machine has no GPU. Check the seat, the power cables and the BIOS, or ask the host team.

2. Is the driver loaded?

    ```bash
    lsmod | grep nvidia
    modprobe nvidia
    journalctl -k -b | grep -iE "nvrm|nvidia|nouveau"
    ```

3. Match the message:

| Message | What to do |
|---|---|
| `Driver/library version mismatch` | The driver was updated. Restart the server |
| `couldn't communicate with the NVIDIA driver` | It isn't loaded. Often it wasn't built for the new kernel: check `dkms status` |
| `Key was rejected by service` | Secure Boot doesn't trust it. [Enroll the key](../drivers/index.md#secure-boot) |
| `No devices were found` | Read the kernel log. The driver may be too new for an old card, or the wrong kind |

**Need the server back quickly?** Start it with the older kernel, and fix the driver later.

## PyTorch Doesn't See the GPU

If `nvidia-smi` works, but your program doesn't use the card:

```bash
python3 -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
echo "$CUDA_VISIBLE_DEVICES"
```

- `None` as the second value means that you have the version for processors only. Install the right one with the [PyTorch selector](https://pytorch.org/get-started/locally/)
- `False` with a CUDA number: the driver may be too old for it. See [Which CUDA does it run?](../drivers/index.md#which-cuda-does-it-run)
- `CUDA_VISIBLE_DEVICES` may hide the card
- In a container, test with `docker run --rm --gpus all ubuntu nvidia-smi`

`nvcc --version` doesn't matter here. PyTorch brings its own CUDA files.

## Out of Memory

Who uses the memory?

```bash
nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv
```

An old program may still hold it. Ask its owner before you stop it.

**When you run a model:** use more compression, a shorter context, or fewer users at once.

**When you train**, in this order:

1. Use a smaller batch, with gradient accumulation.
2. Use [mixed precision](../performance/index.md#4-use-mixed-precision).
3. Turn on gradient checkpointing. It saves memory, but takes more time.
4. Use LoRA instead of full training.

If the message says that a lot is `reserved but unallocated`, set this before you start the program:

```bash
export PYTORCH_ALLOC_CONF=expandable_segments:True
```

`torch.cuda.empty_cache()` gives memory back to **other** programs. It rarely helps your own.

## The GPU Is Slow

```bash
nvidia-smi -q -d PERFORMANCE,TEMPERATURE,POWER
nvidia-smi --query-gpu=clocks_event_reasons.active --format=csv
```

| Value | Means | What to do |
|---|---|---|
| `0x0` | Full speed | Look at [Performance](../performance/index.md) |
| `0x1` | Nothing to do | Normal when idle |
| `0x4` | Power limit | Normal under heavy load |
| `0x8` | The hardware slowed it down a lot | Check heat and power |
| `0x20` | Heat, slowed by the driver | Check fans, filters and air flow |
| `0x40` | Heat, slowed by the hardware | Same, but urgent |
| `0x80` | The server's power supply asked for it | Check the power supplies |

Values can be added together: `0x24` is `0x4` and `0x20`. On older drivers, the name is `clocks_throttle_reasons.active`.

Is the slot slow? Check it **under load**, because cards slow the link down when idle:

```bash
nvidia-smi --query-gpu=pcie.link.gen.current,pcie.link.gen.max,pcie.link.width.current,pcie.link.width.max --format=csv
```

## Xid Errors

The driver writes these to the kernel log:

```bash
journalctl -k | grep -i xid
```

| Xid | Means | First step |
|---|---|---|
| 13, 31 | Often a mistake in the program | Test with another program. If it stays, test the card |
| 48 | Memory error that couldn't be corrected | Stop using the card, and reset it |
| 63 | A bad memory row was replaced | Reset it at the next good time |
| 64 | Replacing a row **failed** | Stop using the card, reset it, and call support if it comes back |
| 79 | The card has fallen off the bus | Restart the server. Check the power, the heat and the seat, and call support |
| 94 | Memory error in one program | Restart that program, and reset the card later |
| 95 | Memory error that affects all programs | Reset the card before you use it again |
| 119, 120 | The card's own controller doesn't answer | Reset the card, and update the driver |

For all others, see [NVIDIA's list](https://docs.nvidia.com/deploy/xid-errors/analyzing-xid-catalog.html).

To reset a card, stop **every** program that uses it, also monitoring:

```bash
nvidia-smi --gpu-reset -i <gpu_number>
```

If it refuses, restart the server.

### Check the memory

```bash
nvidia-smi -q -d ECC,ROW_REMAPPER
```

A few corrected errors are normal. If `Remapping Failure Occurred` says `Yes`, ask the vendor for a new card.

## The Program Stops with a CUDA Error

`device-side assert triggered` is usually a mistake in the program, such as a wrong label number. The message often points to the wrong line. This makes it exact, but slow:

```bash
CUDA_LAUNCH_BLOCKING=1 python3 train.py
```

Use it only to find the mistake.

## Call Support

Collect the data **before** you restart, if you can:

```bash
nvidia-bug-report.sh
dcgmi diag -r 3
```

The first makes a file with logs. Check it for private data before you send it. The second needs the card for itself, and about 15 minutes.

## Verify

- `nvidia-smi` shows every card
- `dcgmi diag -r 2` passes
- There are no new Xid errors after a day of normal work

## See also

- [Known issues](known-issues.md)
- [Drivers](../drivers/index.md)
- [Monitoring](../monitoring/index.md)
