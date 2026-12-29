---
tags:
  - ollama
  - ai
  - local-ai
description: "The Ollama commands for models, chats, the server and the API, with the ones that delete something clearly marked."
---
# Ollama CLI Reference

<div class="kb-summary">
The Ollama commands you need most, and what each one does.

*Applies to: Ollama on Linux, macOS and Windows*
</div>

```d2
direction: right
a: "pull"
b: "run"
c: "ps"
d: "stop"
e: "rm"
a -> b: "Download"
b -> c: "Loaded"
c -> d: "Free memory"
d -> e: "Free disk"
```

!!! note "What was checked"
    The facts come from the [Ollama documentation](https://docs.ollama.com/), read in December 2026. Ollama changes often, so check there for your version. Nothing here was run on a production server.

## Models

| Command | What it does | Changes something? |
|---|---|---|
| `ollama ls` | Lists downloaded models | No |
| `ollama show <model>` | Shows size, context and license | No |
| `ollama show <model> --modelfile` | Shows how it was built | No |
| `ollama pull <model>` | Downloads or updates a model | Uses disk space |
| `ollama cp <model> <new_name>` | Makes a second name | Yes |
| `ollama create <name> -f Modelfile` | Builds your own version. Replaces one with the same name | Yes |
| `ollama rm <model>` | Deletes a model. It doesn't ask first | **Yes** |
| `ollama push <user>/<model>` | Uploads to ollama.com, where others may see it | **Yes** |

## Run

```bash
ollama run llama3.2
ollama run llama3.2 "Explain DNS in two sentences."
ollama run llama3.2 "Summarize this file:" < notes.txt
ollama run gemma3:4b "What is in this picture? ./photo.png"
```

Inside a chat:

| Type | To |
|---|---|
| `/set parameter num_ctx 16384` | Use a longer context |
| `/set verbose` | See the speed after each answer |
| `/show info` | See the model's details |
| `"""` | Start and end text with several lines |
| `/bye` | Leave |

## Memory

```bash
ollama ps
ollama stop <model>
```

`ps` shows loaded models. `stop` removes one from memory, but keeps it on disk.

| `PROCESSOR` says | It means |
|---|---|
| `100% GPU` | All on the GPU. This is what you want |
| `48%/52% CPU/GPU` | It doesn't fit, so part runs on the processor. Slower |
| `100% CPU` | The GPU isn't used |

## Server

```bash
systemctl status ollama
journalctl -u ollama -e
ollama serve --help
```

`ollama serve` starts a server by hand. If the service already runs, it fails because the port is in use.

## API

```bash
curl http://localhost:11434/api/version
curl http://localhost:11434/api/tags
curl http://localhost:11434/api/ps
```

Ask a question:

```bash
curl http://localhost:11434/api/chat -d '{
  "model": "llama3.2",
  "messages": [{"role": "user", "content": "What is BGP?"}],
  "stream": false
}'
```

Load a model early and keep it, then let it go:

```bash
curl http://localhost:11434/api/generate -d '{"model": "llama3.2", "keep_alive": -1}'
curl http://localhost:11434/api/generate -d '{"model": "llama3.2", "keep_alive": 0}'
```

Programs written for OpenAI can use `http://localhost:11434/v1`. Not every feature is there. See [OpenAI compatibility](https://docs.ollama.com/api/openai-compatibility).

## See also

- [Install notes](../install-notes/index.md#change-the-settings) for the settings
- [Models](../models/index.md)
- [Testing](../testing/index.md)
