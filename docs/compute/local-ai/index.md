---
tags:
  - ai
  - compute
description: "Local AI: run open models with Ollama on your own computer or server, and choose, install and watch NVIDIA GPUs."
---
# Local AI & GPU Workloads

<div class="kb-summary">
Run AI models on your own hardware. No data leaves your network.

*Applies to: Ollama and NVIDIA data centre GPUs*
</div>

<div class="kb-grid kb-grid-2">

<a class="kb-card" href="ollama/">
  <strong>Ollama</strong>
  <span>Run open models: setup, commands and fixes.</span>
</a>

<a class="kb-card" href="gpu/">
  <strong>GPU Workloads</strong>
  <span>Choose a card, install the driver, find problems.</span>
</a>

</div>

## Does the model fit?

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Does the model fit\nin the GPU memory?"
y: "Fast"
n: "Partly on the\nprocessor: slow"
o: "Take a smaller model,\nor a smaller version (Q4)"
q -> y: "yes"
q -> n: "no"
n -> o
```

**Rule of thumb:** a model with 8 billion parameters in Q4 needs about 5 GB. Long texts need more. `ollama ps` shows how much runs on the GPU.

!!! warning "Ollama has no login"
    Everybody who reaches the port can use it. Keep it on the local computer, or put a server with a login in front.
