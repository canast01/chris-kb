---
tags:
  - ollama
  - ai
  - local-ai
description: "Choose an Ollama model that fits your GPU memory, understand model tags and quantization, make your own version, and clean up."
---
# Ollama Models

<div class="kb-summary">
Choose a model that fits your memory, and make your own version of it.

*Applies to: Ollama on Linux, macOS and Windows*
</div>

```d2
direction: down
a: "What is the job?"
b: "Pick a model"
q: "Does ollama ps say\n100% GPU?" {shape: diamond}
c: "Test it with\nyour own questions"
d: "Smaller model or\nshorter context"
a -> b -> q
q -> c: "Yes"
q -> d: "No"
d -> b: "Try again"
```

!!! note "What was checked"
    The facts come from the [Ollama documentation](https://docs.ollama.com/), read in December 2026. Ollama changes often, so check there for your version. Nothing here was run on a production server.

## What Fits

The download size is the **least** memory a model needs. The context, which is the text it looks at, needs more on top.

| Model | Download | Good for |
|---|---|---|
| `llama3.2` (3b) | 2.0 GB | Small and fast |
| `gemma3:4b` | 3.4 GB | Small, and can read pictures |
| `llama3.1:8b` | 4.9 GB | General use |
| `qwen3:8b` | 5.2 GB | General use, with a thinking step |
| `gemma3:12b` | 8.2 GB | Better answers on a 12 to 16 GB card |
| `gpt-oss:20b` | 14 GB | Reasoning, on a 16 to 24 GB card |
| `gemma3:27b` | 17 GB | Better answers on a 24 GB card |
| `llama3.1:70b` | 43 GB | Needs more than one card, or a very large one |
| `gpt-oss:120b` | 65 GB | A card with 80 GB or more |
| `nomic-embed-text` | 274 MB | Search. It makes numbers from text, and can't chat |

The sizes are from the [Ollama library](https://ollama.com/library) in December 2026. New models come out often, so look there too.

!!! warning "Check the license"
    "Open" doesn't always mean that you may use it for anything. Run `ollama show <model> --license` before you use a model at work.

## Read a Model Name

`llama3.1:8b-instruct-q4_K_M` has these parts:

- **`llama3.1`** is the family
- **`8b`** is the size: 8 billion parameters
- **`instruct`** means that it's trained to follow instructions
- **`q4_K_M`** is how much it's compressed

Without a tag, you get `latest`. That can change later. On a server, write the full tag.

### Compression (quantization)

| Tag | Size compared with `fp16` | Quality |
|---|---|---|
| `fp16` | Full | The original |
| `q8_0` | About half | Almost the same |
| `q4_K_M` | A bit more than a quarter | Good for most work |
| `q3`, `q2` | Smaller | You notice the loss |

A larger model with `q4_K_M` is often better than a small one with `fp16`. Test it with your own questions.

## Set the Context Length

A longer context lets the model read more, but needs more memory. Ollama chooses a default from your GPU memory:

| GPU memory | Default context |
|---|---|
| Less than 24 GB | 4,000 tokens |
| 24 to 48 GB | 32,000 tokens |
| 48 GB or more | 256,000 tokens |

A token is about three quarters of an English word. If a prompt is longer than the context, **the model doesn't see all of it, and may not tell you**.

Change it for the server with `OLLAMA_CONTEXT_LENGTH`, or for one model in a Modelfile. Then look at `CONTEXT` and `PROCESSOR` in `ollama ps`.

## Make Your Own Version

1. Save this as `Modelfile`:

    ```text
    FROM llama3.1:8b
    PARAMETER temperature 0.2
    PARAMETER num_ctx 16384
    SYSTEM """
    You help infrastructure engineers. Answer briefly.
    If you aren't sure, say so.
    """
    ```

2. Build it and try it:

    ```bash
    ollama create infra-helper -f Modelfile
    ollama run infra-helper "What does a VLAN do?"
    ```

A low `temperature` gives steadier answers. It doesn't make them correct. This changes how the model behaves, but doesn't teach it anything new.

Leave `TEMPLATE` out. Each model needs its own, and a wrong one gives bad answers. An older example here used the wrong template for its model.

## Use a Model File from Somewhere Else

For a GGUF file:

```text
FROM /path/to/model.gguf
```

Then run `ollama create <name> -f Modelfile`. Use files only from people you trust. Ollama doesn't compress GGUF files for you, so download one that's the right size.

## Clean Up

```bash
ollama ls
ollama rm <model>
```

Remove models this way, and don't delete files in the `blobs` folder. Models can share them.

## Verify

- `ollama ps` shows `100% GPU` and the context you want
- It answers your own test questions well
- The license allows what you want to do

## See also

- [Testing](../testing/index.md)
- [GPU sizing](../../gpu/sizing/index.md)
- [CLI reference](../cli-reference/index.md)
