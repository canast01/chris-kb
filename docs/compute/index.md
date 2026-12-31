---
tags:
  - compute
description: "Compute pages: Windows Server, Linux, and local AI with GPUs, with direct links for problems, daily work and security."
---
# Compute

<div class="kb-summary">
Pages for Windows Server, Linux and AI on your own hardware.

*Applies to: Windows Server, Linux, Ollama and NVIDIA GPUs*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="windows-server/">
  <strong>Windows Server</strong>
  <span>Servers, Active Directory and SQL Server.</span>
</a>

<a class="kb-card" href="linux/">
  <strong>Linux</strong>
  <span>RHEL, Rocky and Ubuntu, with databases.</span>
</a>

<a class="kb-card" href="local-ai/">
  <strong>Local AI & GPU</strong>
  <span>Run AI models on your own hardware.</span>
</a>

</div>

## Go directly to

| | Windows Server | Linux |
|---|---|---|
| Something is broken | [Troubleshooting](windows-server/troubleshooting/index.md) | [Troubleshooting](linux/troubleshooting/index.md) |
| Daily work | [Operations](windows-server/operations/index.md) | [Operations](linux/operations/index.md) |
| Make it safer | [Security](windows-server/security/index.md) | [Security](linux/security/index.md) |
| Install | [Deploy](windows-server/deploy/index.md) | [Deploy](linux/deploy/index.md) |

## A server is slow: look here first

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
s: "Server is slow"
c: "Processor busy?"
m: "Memory full?"
d: "Disk waiting?"
n: "Network or\nanother server"
f: "Find the process"
s -> c
c -> f: "yes"
c -> m: "no"
m -> f: "yes"
m -> d: "no"
d -> f: "yes"
d -> n: "no"
```

## See also

- [VMware](../virtualization/vmware/index.md)
- [Storage](../storage/index.md)
- [Networking](../networking/index.md)
