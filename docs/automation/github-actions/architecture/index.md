---
tags:
  - architecture
  - github-actions
description: "Event-driven CI/CD platform embedded in GitHub repositories; workflows defined in YAML trigger on push, PR, schedule, or API call; jobs run in parallel on..."
---
# GitHub Actions — Architecture

<div class="kb-summary">
Event-driven CI/CD platform embedded in GitHub repositories; workflows defined in YAML trigger on push, PR, schedule, or API call; jobs run in parallel on hosted or self-hosted runners; artifacts and outputs bridge job data.

*Applies to: GitHub Actions*
</div>

![GitHub Actions — Architecture — Diagram](../../../assets/automation-github-actions-architecture-diagram.svg)
![GitHub Actions Architecture](../../../assets/github-actions-architecture-overview.svg)

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Events, workflows, jobs, steps, runners, concurrency, and artifacts.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Integration with other platforms and external systems.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Sizing guidelines, design standards, and best practices.</span>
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

## Core Execution Model

