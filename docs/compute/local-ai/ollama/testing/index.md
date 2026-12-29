---
tags:
  - ollama
  - ai
  - local-ai
description: "Test the Ollama API, measure tokens per second the right way, and compare models with your own questions."
---
# Ollama Testing and Benchmarking

<div class="kb-summary">
Test the API, measure the speed, and compare models fairly.

*Applies to: Ollama on Linux, macOS and Windows*
</div>

```d2
direction: right
a: "Does it answer?"
b: "Is it fast enough?"
c: "Is the answer good?"
d: "Does it hold up\nwith many users?"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from the [Ollama documentation](https://docs.ollama.com/), read in December 2026. Ollama changes often, so check there for your version. Nothing here was run on a production server.

## Before you begin

- **Access:** a computer that can reach Ollama. The examples use `curl`, `jq` and Python
- **Changes:** tests use the GPU, so they slow down other users
- **Names:** replace anything in `<angle_brackets>` with your own value

## Test the API

```bash
curl -fsS http://localhost:11434/api/version
curl -fsS http://localhost:11434/api/chat -d '{
  "model": "llama3.1:8b",
  "messages": [{"role": "user", "content": "What is a container?"}],
  "stream": false
}' | jq -r '.message.content'
```

The same test for programs written for OpenAI:

```bash
curl -fsS http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" -d '{
  "model": "llama3.1:8b",
  "messages": [{"role": "user", "content": "What is a container?"}]
}' | jq -r '.choices[0].message.content'
```

An embedding model, for search:

```bash
curl -fsS http://localhost:11434/api/embed -d '{
  "model": "nomic-embed-text",
  "input": "The sky is blue"
}' | jq '.embeddings[0] | length'
```

The number must be the same as in your vector database.

## Measure the Speed

The quick way:

```bash
ollama run llama3.1:8b --verbose "Write 200 words about DNS."
```

`eval rate` is the speed of the answer, in tokens per second. `prompt eval rate` is how fast it reads the question.

To compare models, this script loads each one first, so that loading time doesn't count. Then it asks three times:

```python
#!/usr/bin/env python3
"""speed.py model [model ...]"""
import json
import statistics
import sys
import urllib.request

URL = "http://localhost:11434/api/generate"
PROMPT = "Explain what a network switch does, in about 200 words."


def ask(body):
    request = urllib.request.Request(URL, json.dumps(body).encode())
    with urllib.request.urlopen(request, timeout=600) as answer:
        return json.load(answer)


def rate(result):
    return result["eval_count"] / (result["eval_duration"] / 1e9)


if __name__ == "__main__":
    for model in sys.argv[1:]:
        ask({"model": model, "stream": False})
        rates = [
            rate(ask({"model": model, "prompt": PROMPT, "stream": False,
                      "options": {"seed": n, "num_predict": 300}}))
            for n in range(3)
        ]
        print(f"{model:30} {statistics.median(rates):7.1f} tokens per second")
```

For a fair test:

- Check that `ollama ps` shows `100% GPU` for each model
- Use the same context length
- Nobody else uses the GPU
- Also try a prompt as long as your real ones

An older version of this page had a table with speeds for different cards. It had no source, so it's gone. Measure your own.

## Is the Answer Good?

Speed says nothing about quality.

1. Write 20 to 50 questions from your real work, with the right answers.
2. Ask each model the same questions.
3. Let someone who knows the subject check the answers, without seeing which model wrote them.
4. Keep the questions, and ask them again after each update.

Models can sound sure and be wrong. Don't run commands from an answer before you check them.

## Many Users

By default, a model answers one request at a time, and the others wait. Test with as many requests as you expect, and watch the time to the first word.

To answer more at once, raise `OLLAMA_NUM_PARALLEL`, and check that the model still fits. If you need to serve many people, look at a server made for that, such as [vLLM](https://docs.vllm.ai/).

## Verify

- The API answers from the computer that will use it
- You wrote down the model tag, the Ollama version, the context and the speed
- Your own questions get good answers

## See also

- [Models](../models/index.md)
- [GPU usage](../gpu-usage/index.md)
- [GPU monitoring](../../gpu/monitoring/index.md)
