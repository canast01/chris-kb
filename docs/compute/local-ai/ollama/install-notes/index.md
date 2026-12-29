---
tags:
  - ollama
  - ai
  - local-ai
description: "Install and update Ollama on Linux, macOS, Windows and Docker, change its settings, and share it on the network safely."
---
# Ollama Installation Notes

<div class="kb-summary">
Install Ollama, change its settings, and share it safely.

*Applies to: Ollama on Linux, macOS and Windows*
</div>

```d2
direction: right
a: "Install"
b: "Check the GPU"
c: "Change settings"
d: "Test"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from the [Ollama documentation](https://docs.ollama.com/), read in December 2026. Ollama changes often, so check there for your version. Nothing here was run on a production server.

## Before you begin

- **Access:** an administrator account on Linux. Windows and macOS don't need one
- **Changes:** get approval, agree on a time, and tell the people who use it
- **Names:** replace anything in `<angle_brackets>` with your own value

## Install on Linux

1. Install the GPU driver first. See [Drivers](../../gpu/drivers/index.md). Ollama needs driver 550 or newer, and 570 or newer for older cards. You don't need the CUDA toolkit.
2. Download the script, read it, then run it:

    ```bash
    curl -fsSL https://ollama.com/install.sh -o install.sh
    less install.sh
    sh install.sh
    ```

3. Check it:

    ```bash
    ollama -v
    systemctl status ollama
    ```

It runs as the user `ollama`. Models are in `/usr/share/ollama/.ollama/models`.

For a server, choose the version yourself, so that an update never comes as a surprise:

```bash
OLLAMA_VERSION=<version> sh install.sh
```

## Install on macOS

You need macOS 14 or newer. Download the app from [ollama.com](https://ollama.com/download). Macs with an M-series chip use the GPU. Intel Macs use only the processor.

## Install on Windows

You need Windows 10 22H2 or newer, and NVIDIA driver 551.61 or newer. Download the installer from [ollama.com](https://ollama.com/download).

It's an app that starts when you log in, and **not** a Windows service. For a server, use the zip file and a service tool. See [Ollama's Windows page](https://docs.ollama.com/windows).

## Install with Docker

For an NVIDIA GPU, install the [Container Toolkit](../../gpu/drivers/index.md#use-the-gpu-in-containers) first.

```bash
docker run -d --gpus=all --restart unless-stopped \
  -v ollama:/root/.ollama -p 127.0.0.1:11434:11434 \
  --name ollama ollama/ollama:<version>
```

- Without a GPU, leave out `--gpus=all`
- For AMD, use the `rocm` image, with `--device /dev/kfd --device /dev/dri` instead of `--gpus=all`
- `127.0.0.1:` in front of the port keeps other computers out. Without it, Docker opens the port to the network, often past your firewall
- On a Mac, Docker can't use the GPU. Use the app

## Change the Settings

On Linux:

1. Open the service settings:

    ```bash
    systemctl edit ollama
    ```

2. Add one line for each setting:

    ```ini
    [Service]
    Environment="OLLAMA_KEEP_ALIVE=30m"
    Environment="OLLAMA_CONTEXT_LENGTH=16384"
    ```

3. Restart. This unloads every model, and stops answers that are still being written:

    ```bash
    systemctl daemon-reload
    systemctl restart ollama
    ```

On macOS, use `launchctl setenv <name> <value>`, and on Windows, the environment variables of your account. Then restart the app. In Docker, add `-e <name>=<value>`.

Settings must be on the **server**. Putting them in front of `ollama run` changes nothing when Ollama runs as a service.

| Setting | Default | What it does |
|---|---|---|
| `OLLAMA_HOST` | `127.0.0.1:11434` | The address and port it listens on |
| `OLLAMA_MODELS` | See above | The folder for the models |
| `OLLAMA_CONTEXT_LENGTH` | Depends on GPU memory | How much text a model can look at |
| `OLLAMA_KEEP_ALIVE` | `5m` | How long a model stays in memory after the last request |
| `OLLAMA_NUM_PARALLEL` | 1, except on some Macs | Requests at the same time for each model. Each one needs more memory |
| `OLLAMA_MAX_LOADED_MODELS` | 3 for each GPU, or 3 without one | Models in memory at the same time, if they fit |
| `OLLAMA_MAX_QUEUE` | 512 | Waiting requests. After that, it answers with error 503 |

To see all of them, run `ollama serve --help`.

### Move the models to another disk

```bash
mkdir -p <folder>
chown ollama:ollama <folder>
```

Then set `OLLAMA_MODELS=<folder>`, and restart. Models in the old folder aren't moved: copy them, or download them again.

## Let Others Use It

!!! danger "Ollama has no login"
    If you open it to the network, anyone who can reach it can run, download and delete models. **Never open port 11434 to the internet.**

The safest way: leave Ollama on `127.0.0.1`, and put a web server such as nginx in front of it. Let that do the encryption (TLS) and the login:

```text
location / {
    proxy_pass http://localhost:11434;
    proxy_set_header Host localhost:11434;
    proxy_buffering off;
    proxy_read_timeout 600s;
}
```

This is only the part that passes requests on. Add TLS and a login **before** you use it.

If you must open it directly, set `OLLAMA_HOST=<server_address>:11434`, and let the firewall allow only the servers that need it. On RHEL and Rocky:

```bash
firewall-cmd --permanent --add-rich-rule='rule family="ipv4" source address="<client_address>" port port="11434" protocol="tcp" accept'
firewall-cmd --reload
```

## Keep Everything Local

To turn off Ollama's cloud models and web search, set `OLLAMA_NO_CLOUD=1` and restart. The log then says `Ollama cloud disabled: true`.

Behind a proxy, set `HTTPS_PROXY`. Don't set `HTTP_PROXY`, because it can break the connection to Ollama itself.

## Update

- **Linux:** run the install script again, with the version you want
- **macOS and Windows:** the app downloads updates by itself. Choose **Restart to update**
- **Docker:** pull the new image, then remove the container and start it again with the same volume. The models stay in the volume

Test your most important prompts after an update. Answers can change.

## Verify

```bash
curl http://localhost:11434
ollama run llama3.2 "Say hello."
ollama ps
```

- The first says `Ollama is running`
- `PROCESSOR` says `100% GPU`, if you have a GPU
- From another computer, only those who should reach it can

## See also

- [CLI reference](../cli-reference/index.md)
- [GPU usage](../gpu-usage/index.md)
- [Troubleshooting](../troubleshooting/index.md)
