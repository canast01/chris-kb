---
tags:
  - gpu
  - ai
  - local-ai
description: "Watch NVIDIA GPUs with nvidia-smi, DCGM and Prometheus: which numbers matter, which alerts to set, and how to run a health check."
---
# GPU Monitoring

<div class="kb-summary">
Which GPU numbers matter, and how to get an alert before users notice.

*Applies to: NVIDIA data center and RTX GPUs on Linux*
</div>

```d2
direction: right
g: "GPU"
d: "DCGM exporter\nport 9400"
p: "Prometheus"
a: "Alerts"
v: "Grafana"
g -> d -> p
p -> a
p -> v
```

!!! note "What was checked"
    The facts come from the [NVIDIA](https://docs.nvidia.com/datacenter/tesla/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** watching only reads. The longer DCGM tests need the GPU for themselves
- **Names:** replace anything in `<angle_brackets>` with your own value

## A Quick Look

```bash
nvidia-smi
nvidia-smi dmon -s pucm -d 2
nvidia-smi pmon -c 1
```

The second shows a new line every two seconds, and the third shows which program uses which card. To save numbers to a file:

```bash
nvidia-smi --query-gpu=timestamp,index,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw \
  --format=csv -l 5
```

## What the Numbers Mean

| Number | What to know |
|---|---|
| `utilization.gpu` | How often the GPU did **something**. 100% doesn't mean that it works at full speed |
| `utilization.memory` | How busy the memory is. It's **not** how full it is |
| `memory.used` | How full it is. Some programs take nearly all of it on purpose |
| `temperature.gpu` | Compare it with the limits of your own card, below |
| `power.draw` | Near the limit under load is normal |
| `clocks_event_reasons.active` | Why the card isn't at full speed |

The temperature limits are different for each card. Ask yours:

```bash
nvidia-smi -q -d TEMPERATURE
```

## Health Checks with DCGM

DCGM is NVIDIA's tool for data center cards. It comes from the same repository as the driver. Use the CUDA number that your driver shows, here 13:

```bash
apt install datacenter-gpu-manager-4-cuda13    # RHEL and Rocky: dnf
systemctl enable --now nvidia-dcgm
dcgmi discovery -l
```

First say what to watch, wait a minute, then ask:

```bash
dcgmi health -g 0 -s a
dcgmi health -g 0 -c
```

Without the first command, there's nothing to report, and that can look healthy. Set it again after DCGM restarts.

### Test a card

| Command | Takes about | Needs the GPU for itself? |
|---|---|---|
| `dcgmi diag -r 1` | Seconds | No |
| `dcgmi diag -r 2` | 2 minutes | Yes |
| `dcgmi diag -r 3` | 15 minutes | Yes |

It takes longer with more cards. Stop your programs before level 2 or 3: these tests put the card under load.

## Prometheus and Grafana

Start the exporter on each GPU server. Choose a fixed version from [its page](https://docs.nvidia.com/datacenter/dcgm/latest/installation/install-dcgm-exporter.html):

```bash
docker run -d --restart unless-stopped --gpus all --cap-add SYS_ADMIN \
  -p <server_address>:9400:9400 --name dcgm-exporter \
  nvcr.io/nvidia/k8s/dcgm-exporter:<version>
curl http://<server_address>:9400/metrics | head
```

It has no login, so let only Prometheus reach port 9400.

```yaml
scrape_configs:
  - job_name: dcgm
    static_configs:
      - targets: ['<gpu_server_1>:9400', '<gpu_server_2>:9400']
```

### Alerts

```yaml
groups:
  - name: gpu
    rules:
      - alert: GpuExporterDown
        expr: up{job="dcgm"} == 0
        for: 5m
      - alert: GpuXidError
        expr: DCGM_FI_DEV_XID_ERRORS > 0
      - alert: GpuHot
        expr: DCGM_FI_DEV_GPU_TEMP > 85
        for: 5m
      - alert: GpuMemoryNearlyFull
        expr: DCGM_FI_DEV_FB_USED / (DCGM_FI_DEV_FB_USED + DCGM_FI_DEV_FB_FREE) > 0.95
        for: 10m
```

- **`GpuExporterDown`** matters most. Without it, a dead server looks quiet
- **`GpuXidError`** shows the **last** Xid number, so it can stay on after the problem is gone. See [Xid errors](../troubleshooting/index.md#xid-errors)
- **`GpuHot`:** 85 is only a start. Set it below the slowdown limit of your card
- **`GpuMemoryNearlyFull`:** leave it out for programs that fill the memory on purpose

An older version of this page divided used memory by **free** memory. That alert came on when the card was only half full.

## Verify

- All targets are `UP` in Prometheus
- The numbers match `nvidia-smi`
- You tested an alert: stop the exporter, and check that the message arrives

## See also

- [Troubleshooting](../troubleshooting/index.md)
- [Performance](../performance/index.md)
- [DCGM documentation](https://docs.nvidia.com/datacenter/dcgm/latest/)
