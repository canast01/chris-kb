---
tags:
  - ollama
  - local-ai
  - troubleshooting
search:
  boost: 1.5
description: "Fix common Ollama problems: no connection, GPU not found, models that do not load, slow or cut-off answers, and a service that does not start."
---
# Ollama Troubleshooting

<div class="kb-summary">
Find out why Ollama is slow, silent or not using the GPU.

*Applies to: Ollama on Linux, macOS and Windows*
</div>

```d2
direction: down
q: "What is wrong?" {shape: diamond}
a: "Can't connect"
b: "GPU isn't found"
c: "Model doesn't load"
d: "Slow answers"
q -> a: "No answer"
q -> b: "100% CPU"
q -> c: "An error"
q -> d: "It works, but"
```

!!! note "What was checked"
    The facts come from the [Ollama documentation](https://docs.ollama.com/), read in December 2026. Ollama changes often, so check there for your version. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** most steps only read. Get approval, and agree on a time, before you change anything. A restart of Ollama stops running answers
- **Names:** replace anything in `<angle_brackets>` with your own value

## Start Here

```bash
systemctl status ollama
curl http://localhost:11434
ollama ps
journalctl -u ollama -n 100 --no-pager
```

| System | Where the log is |
|---|---|
| Linux | `journalctl -u ollama` |
| macOS | `~/.ollama/logs/server.log` |
| Windows | `%LOCALAPPDATA%\Ollama\server.log` |
| Docker | `docker logs <container>` |

For more detail, set `OLLAMA_DEBUG=1` for the **service** and restart it. Turn it off afterwards, because the log can then hold prompts.

## I Can't Connect

**On the same server:**

```bash
ss -tlnp | grep 11434
```

No output means that Ollama doesn't run. See [The service doesn't start](#the-service-doesnt-start).

**From another computer:** if it shows `127.0.0.1:11434`, only the server itself can connect. That's the default, and it's on purpose. Read [Let others use it](../install-notes/index.md#let-others-use-it) before you change it.

**From a container:** `localhost` there means the container itself, and not the server. Use the server's address, or put both containers in one Docker network.

**From a web page:** if the browser blocks it, add the page's address to `OLLAMA_ORIGINS`. Don't use `*`.

## The GPU Isn't Found

1. Does the driver work?

    ```bash
    nvidia-smi
    ```

    If not, fix [the driver](../../gpu/troubleshooting/index.md#the-gpu-isnt-found) first.

2. Is it new enough? Ollama needs 550, or 570 for older cards.

3. What did Ollama find when it started?

    ```bash
    journalctl -u ollama -b --no-pager | grep -iE "gpu|cuda|rocm|vram"
    ```

4. **After sleep mode**, or if the log shows code 3, 46, 100 or 999, load this part of the driver again. Stop every program that uses the GPU first:

    ```bash
    systemctl stop ollama
    rmmod nvidia_uvm && modprobe nvidia_uvm
    systemctl start ollama
    ```

5. **In Docker**, test the GPU without Ollama:

    ```bash
    docker run --rm --gpus all ubuntu nvidia-smi
    ```

    If this fails, set up the [Container Toolkit](../../gpu/drivers/index.md#use-the-gpu-in-containers). If the GPU works at first and disappears later, see [Known issues](known-issues.md).

## A Model Doesn't Load

| The message | What to do |
|---|---|
| `model not found` | Check the name with `ollama ls`, then `ollama pull <model>` |
| `requires more system memory` or `out of memory` | [Make it fit](../gpu-usage/index.md#make-a-model-fit) |
| `requires a newer version of Ollama` | [Update Ollama](../install-notes/index.md#update) |
| `no space left on device` | Remove models with `ollama rm`, or [move them](../install-notes/index.md#move-the-models-to-another-disk) |
| The download stops | Run `ollama pull` again. It goes on where it stopped |

## Answers Are Slow

1. `ollama ps`: does it say `100% GPU`? If not, [make it fit](../gpu-usage/index.md#make-a-model-fit). This is the most common cause.
2. Is only the **first** answer slow? The model was being loaded. Raise `OLLAMA_KEEP_ALIVE`.
3. Do others use it too? Requests wait in a line.
4. Is the GPU too hot? See [The GPU is slow](../../gpu/troubleshooting/index.md#the-gpu-is-slow).

## Answers Are Bad or Cut Off

- **It forgets the start of a long text:** the context is too short. See [Set the context length](../models/index.md#set-the-context-length)
- **It stops in the middle:** check `num_predict` in your program or Modelfile
- **It repeats itself or writes nonsense:** remove your own `TEMPLATE`, and test the original model
- **Different after an update:** the tag `latest` may now be another model. Use a full tag

## The Service Doesn't Start

```bash
systemctl status ollama
journalctl -u ollama -b -n 50 --no-pager
```

- **`address already in use`:** something else has the port. Find it with `ss -tlnp | grep 11434`. It's often a second Ollama that someone started by hand. Ask before you stop it
- **`permission denied`:** the `ollama` user can't read the model folder. Check **every** folder on the way with `namei -l <folder>`

## Verify

- `ollama ps` shows `100% GPU`
- Your program gets an answer, and not only `curl` on the server
- It still works after a restart
- `OLLAMA_DEBUG` is off again

## See also

- [Known issues](known-issues.md)
- [GPU troubleshooting](../../gpu/troubleshooting/index.md)
- [Ollama's own guide](https://docs.ollama.com/troubleshooting)
