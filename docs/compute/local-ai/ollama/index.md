---
tags:
  - ollama
  - ai
  - local-ai
description: "Ollama runs open AI models on your own computer or server. Start here for setup, models, GPU use, testing, commands and fixes."
---
# Local AI — Ollama

<div class="kb-summary">
Ollama runs open AI models on your own computer or server, so your prompts stay with you.

*Applies to: Ollama on Linux, macOS and Windows*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="install-notes/"><strong>Install Notes</strong><span>Set it up on Linux, macOS, Windows or Docker, and change its settings.</span></a>
<a class="kb-card" href="models/"><strong>Models</strong><span>Choose a model that fits your memory, and make your own version.</span></a>
<a class="kb-card" href="gpu-usage/"><strong>GPU Usage</strong><span>Check that the GPU is used, and choose which one.</span></a>
<a class="kb-card" href="cli-reference/"><strong>CLI Reference</strong><span>The commands and settings you need most.</span></a>
<a class="kb-card" href="testing/"><strong>Testing</strong><span>Test the API, and measure the speed.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Slow answers, no GPU, no connection.</span></a>
</div>

```d2
direction: right
a: "Your program"
o: "Ollama\nport 11434"
m: "Model on disk"
g: "GPU, or CPU\nif it doesn't fit"
a -> o: "Prompt"
m -> o: "Loaded once"
o -> g: "Runs on"
o -> a: "Answer"
```

## What You Should Know First

- **Memory decides which model you can run.** If the model and its context don't fit in GPU memory, part of the work moves to the processor, and answers get much slower. See [Models](models/index.md#what-fits)
- **There's no login.** Anyone who can reach port 11434 can use it, and can also delete models. By default only the same computer can reach it. Read [Let others use it](install-notes/index.md#let-others-use-it) before you change that
- **Some models run in Ollama's cloud.** Their names end in `cloud`, and your prompts leave your network. You can [turn that off](install-notes/index.md#keep-everything-local)

## Try It

```bash
ollama run llama3.2 "What is a VLAN? Answer in one sentence."
ollama ps
```

The second command shows if the model runs on the GPU.

## See also

- [GPU workloads](../gpu/index.md)
- [Known issues](troubleshooting/known-issues.md)
