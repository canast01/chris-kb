---
tags:
  - github-actions
  - operations
---
# GitHub Actions — Install & Upgrade

```bash
cd /opt/actions-runner   # or wherever the runner is installed
./config.sh --version
```

```text title="Expected output"
Prints the runner version only (for example 2.338.2); compare with https://github.com/actions/runner/releases
```

```yaml
on: workflow_dispatch
jobs:
  validate:
    runs-on: [self-hosted, <runner-label>]
    steps:
      - run: echo "Runner version check"
      - run: /opt/actions-runner/config.sh --version
```

```d2
direction: right

plan: "Plan" {shape: oval}
verify: "Verify" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> verify
verify -> validate
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Github Actions — Deploy](../../deploy/)
