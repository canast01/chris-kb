---
tags:
  - troubleshooting
  - ollama
  - local-ai
  - known-issues
description: "Known Ollama problems with their cause and fix: GPU lost in Docker, old AMD drivers, sleep mode, error 503, and settings that have no effect."
---
# Ollama — Known Issues and Error Codes

<div class="kb-summary">
Known Ollama problems, why they happen, and what to do.

*Applies to: Ollama on Linux, macOS and Windows*
</div>

```d2
direction: right
a: "Read the log"
b: "Find the problem here"
c: "Fix it"
d: "Test again"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from the [Ollama documentation](https://docs.ollama.com/), read in December 2026. Ollama changes often, so check there for your version. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** most fixes restart Ollama or Docker, and that stops running answers
- **Names:** replace anything in `<angle_brackets>` with your own value

## The GPU

| What you see | Why | What to do |
|---|---|---|
| Works on the GPU in Docker, then changes to the processor | Docker and systemd manage devices in different ways | In `/etc/docker/daemon.json`, add `"exec-opts": ["native.cgroupdriver=cgroupfs"]`, and restart Docker. All containers restart. Don't do this on a Kubernetes node |
| No GPU after sleep mode | A fault in the NVIDIA driver | [Load `nvidia_uvm` again](index.md#the-gpu-isnt-found) |
| AMD: `failed to finish discovery before timeout` | The AMD driver is older than ROCm 7 | Install ROCm 7, and restart the server |
| AMD: the card isn't found | The `ollama` user may not use it | Add it to the groups `render` and `video` |
| AMD: nonsense answers with several cards | A known limit | See [AMD's notes](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/install/installrad/native_linux/mgpu.html) |
| A new driver doesn't see an old card | NVIDIA driver 580 is the last one for Maxwell, Pascal and Volta | Stay on 580. It gets fixes until June 2028 |

## The Server

| What you see | Why | What to do |
|---|---|---|
| Error `503` | Too many requests are waiting | Send fewer at once, or raise `OLLAMA_MAX_QUEUE`. A longer line doesn't make it faster |
| A setting does nothing | It was set in your shell, and not for the service | [Set it for the service](../install-notes/index.md#change-the-settings) |
| Programs can't start from `/tmp` | `/tmp` is mounted with `noexec` | Set `OLLAMA_TMPDIR` to a folder that `ollama` may write to |
| Downloads fail behind a proxy | Ollama doesn't know the proxy | Set `HTTPS_PROXY`, and add the proxy's certificate to the system. Don't set `HTTP_PROXY` |
| A model is slower after more users came | Parallel requests need more memory, and part moved to the processor | Lower `OLLAMA_NUM_PARALLEL`, or use a shorter context |

## Old Advice That's Wrong

- **"Install the CUDA toolkit."** Ollama brings what it needs. Only the driver is required
- **"Stop whatever uses the port."** Find out what it is first
- **"Set `OLLAMA_HOST=0.0.0.0` to fix the connection."** It works, but opens a server without a login to everyone on the network

## Verify

- The log shows no new errors after the fix
- `ollama ps` shows `100% GPU`

## See also

- [Troubleshooting](index.md)
- [GPU known issues](../../gpu/troubleshooting/known-issues.md)
- [Issues on GitHub](https://github.com/ollama/ollama/issues)
