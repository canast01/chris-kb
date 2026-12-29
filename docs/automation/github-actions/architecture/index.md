---
tags:
  - architecture
  - github-actions
description: "How GitHub Actions is built: events, workflows, jobs and runners, and the size of the runners from GitHub."
---
# GitHub Actions — Architecture

<div class="kb-summary">
How GitHub Actions is built, and how big the runners from GitHub are.
</div>


<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Events, workflows, jobs, steps, runners and limits.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>AWS, Vault, containers, Slack and other systems.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Our rules for a safe and simple workflow.</span>
</a>

</div>

## GitHub-Hosted Runner Specs

Standard runners, public repositories (private repositories: Linux and Windows x64 get 2 vCPU / 8 GB). Source: [GitHub-hosted runners reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners).

| Label | OS | vCPU | RAM |
|---|---|---|---|
| `ubuntu-latest` / `ubuntu-26.04` | Ubuntu 26.04 LTS (`ubuntu-latest` moved from 24.04, rollout 19 Oct to 19 Nov 2026, [runner-images #14748](https://github.com/actions/runner-images/issues/14748)) | 4 | 16 GB |
| `ubuntu-24.04` / `ubuntu-22.04` | Ubuntu 24.04 / 22.04 LTS | 4 | 16 GB |
| `windows-latest` / `windows-2025` | Windows Server 2025 | 4 | 16 GB |
| `windows-2022` | Windows Server 2022 | 4 | 16 GB |
| `macos-latest` / `macos-26` | macOS 26 (arm64, M1) | 3 | 7 GB |
| `macos-15` | macOS 15 (arm64, M1) | 3 | 7 GB |

## How the Parts Fit Together

```d2
direction: right
e: "Event\npush, schedule, click"
w: "Workflow\na YAML file"
j: "Jobs\neach on its own runner"
r: "Result\ncheck, package, deployment"
e -> w -> j -> r
```

More: [How it works](how-it-works/index.md).

## See also

- [Ports](ports.md)
- [Environment Setup](../deploy/index.md)
- [Hardening](../security/hardening/index.md)
