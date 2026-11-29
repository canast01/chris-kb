---
tags:
  - architecture
  - github-actions
description: "GitHub Actions design standards: workflow file structure, reusable workflow patterns, environment gates, secret scoping, and self-hosted runner sizing..."
---
# GitHub Actions — Standards


<div class="kb-summary">
GitHub Actions design standards: workflow file structure, reusable workflow patterns, environment gates, secret scoping, and self-hosted runner sizing guidelines.

*Applies to: GitHub Actions*
</div>
![GitHub Actions — Standards](../../../../assets/automation-github-actions-architecture-design-standards-inde.svg)


```d2
direction: down

workflow_file_structure: "Workflow File Structure" {shape: rectangle}
reusable_workflows: "Reusable Workflows" {shape: rectangle}
composite_actions: "Composite Actions" {shape: rectangle}
runner_standards: "Runner Standards" {shape: rectangle}
action_version_pinning: "Action Version Pinning" {shape: rectangle}
caching: "Caching" {shape: rectangle}

workflow_file_structure -> reusable_workflows: hardens
reusable_workflows -> composite_actions: hardens
composite_actions -> runner_standards: hardens
runner_standards -> action_version_pinning: hardens
action_version_pinning -> caching: hardens
```

## Workflow File Structure


!!! warning "Do not use `permissions: write-all`"
    `write-all` grants excessive access. Set permissions explicitly per job, and only grant what each job needs.

## Reusable Workflows

```yaml
# .github/workflows/reusable-deploy.yml
on:
  workflow_call:
    inputs:
      environment:
        required: true
        type: string
      image-tag:
        required: true
        type: string
    secrets:
      deploy-key:
        required: true

jobs:
  deploy:
    runs-on: ubuntu-24.04
    environment: ${{ inputs.environment }}
    steps:
      - name: Deploy
        run: ./deploy.sh ${{ inputs.image-tag }}
        env:
          DEPLOY_KEY: ${{ secrets.deploy-key }}
```

```yaml
# Caller workflow
jobs:
  deploy-staging:
    needs: build
    uses: ./.github/workflows/reusable-deploy.yml
    with:
      environment: staging
      image-tag: ${{ needs.build.outputs.image-tag }}
    secrets:
      deploy-key: ${{ secrets.STAGING_DEPLOY_KEY }}
```

## Composite Actions

```yaml
# .github/actions/setup-python-env/action.yml
name: Setup Python Environment
description: Install Python and project dependencies with caching

inputs:
  python-version:
    required: false
    default: "3.12"

runs:
  using: composite
  steps:
    - uses: actions/setup-python@v7
      with:
        python-version: ${{ inputs.python-version }}
        cache: pip

    - name: Install dependencies
      shell: bash
      run: pip install -r requirements.txt
```

## Runner Standards

```yaml
# Standard runners by use case
runs-on: ubuntu-24.04      # Linux — prefer specific version over ubuntu-latest
runs-on: windows-2022      # Windows
runs-on: macos-15          # macOS (arm64)

# Self-hosted for resources, VPN access, or large assets
runs-on: [self-hosted, linux, prod]
```

!!! tip "Pin to specific runner versions"
    `ubuntu-latest` moves to a new OS version over a 1–2 month migration (it moved to Ubuntu 26.04 in Oct–Nov 2026, [runner-images #14748](https://github.com/actions/runner-images/issues/14748)). Pin to `ubuntu-24.04` in production workflows to avoid unexpected breaks.

## Action Version Pinning

```yaml
# Pin to SHA — most secure (immutable)
- uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1

# Pin to major version tag — balance of safety and updates
- uses: actions/checkout@v7         # acceptable for trusted actions

# Never use @main or @master — unpredictable
```

## Caching

```yaml
# Dependency caching
- uses: actions/cache@v6
  with:
    path: |
      ~/.npm
      ~/.cache/pip
      ~/.m2/repository
    key: ${{ runner.os }}-deps-${{ hashFiles('**/package-lock.json', '**/requirements.txt') }}
    restore-keys: |
      ${{ runner.os }}-deps-

# Docker layer caching
- uses: docker/build-push-action@v7
  with:
    cache-from: type=gha
    cache-to: type=gha,mode=max
```

## Job Dependencies and Concurrency

```yaml
jobs:
  build:
    runs-on: ubuntu-24.04
    steps: [...]

  test:
    needs: build
    runs-on: ubuntu-24.04
    steps: [...]

  deploy:
    needs: [build, test]
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-24.04
    steps: [...]

# Prevent concurrent deployments to same environment
concurrency:
  group: deploy-${{ github.ref }}-${{ inputs.environment }}
  cancel-in-progress: false   # queue, don't cancel in-flight deploys
```

## Matrix Strategy

```yaml
jobs:
  test:
    strategy:
      matrix:
        os: [ubuntu-24.04, windows-2022]
        python: ["3.11", "3.12"]
        exclude:
          - os: windows-2022
            python: "3.11"
      fail-fast: false     # don't cancel other matrix jobs on failure
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/setup-python@v7
        with:
          python-version: ${{ matrix.python }}
```

## Artifact Management

```yaml
# Upload build artifacts
- uses: actions/upload-artifact@v7
  with:
    name: build-output-${{ github.sha }}
    path: dist/
    retention-days: 7      # don't keep forever

# Download in subsequent job
- uses: actions/download-artifact@v8
  with:
    name: build-output-${{ github.sha }}
    path: dist/
```

## Notification Standards

```yaml
# Always notify on failure in production deploys
- name: Notify Slack on failure
  if: failure() && github.ref == 'refs/heads/main'
  uses: slackapi/slack-github-action@v4
  with:
    method: chat.postMessage
    token: ${{ secrets.SLACK_BOT_TOKEN }}
    payload: |
      channel: "C0123ALERTS"
      text: "Deploy failed: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}"
```

## Workflow Checklist

| Standard | Check |
|---|---|
| Explicit permissions set | `permissions:` block present |
| Actions pinned to version | No `@main` or floating tags |
| Secrets not echoed | No `echo ${{ secrets.X }}` |
| `concurrency` on deploy workflows | Prevents race conditions |
| `fail-fast: false` on matrix | Don't hide failures |
| Environment gate on prod deploys | `environment: production` |
| Notifications on failure | Slack / email on `if: failure()` |
| `workflow_dispatch` on all workflows | Manual trigger available |
| Artifact retention set | `retention-days` specified |

---

## See also

- [Github Actions — Deploy](../../deploy/)
