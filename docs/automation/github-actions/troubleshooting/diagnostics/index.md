---
tags:
  - github-actions
  - troubleshooting
search:
  boost: 1.5
description: "Find the cause of a failed GitHub Actions run: read logs, turn on debug output, check OIDC, secrets and self-hosted runners step by step."
---
# GitHub Actions — Diagnostics

<div class="kb-summary">
Find the cause of a failed run, step by step.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: down
l: "1. First error\nin the log"
c: "2. What changed\nsince the last good run?"
d: "3. Debug log"
s: "4. OIDC, secret\nor runner?"
l -> c -> d -> s
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- **Access:** read access for the logs. Write access for debug logs. Admin for runners
- **Changes:** running a job again repeats **everything** it does, also a deployment
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

## 1. Read the First Error

```bash
gh run list --status failure --limit 5
gh run view <run-id>
gh run view <run-id> --log-failed
```

Look for the **first** error, not the last one. `Process completed with exit code 1` only says that a command failed. The reason is above it.

| Exit code | Often means |
|---|---|
| 1 | The program found a mistake |
| 126 | The file isn't allowed to run. Use `chmod +x`, or start it with `bash` |
| 127 | The command isn't installed, or the name is wrong |
| 137 | Something killed the process, often because the memory was full |
| 143 | The job was cancelled, or the runner stopped |

## 2. Compare with the Last Good Run

```bash
gh run list --workflow <file.yml> --branch main --status success --limit 1
gh run view <good-run-id> --log > good.log
gh run view <bad-run-id> --log > bad.log
grep -E 'Image:|Version:|Download action' good.log
grep -E 'Image:|Version:|Download action' bad.log
```

This shows another image, or another version of an action. Look at the code changes too.

## 3. Turn On the Debug Log

For one run:

```bash
gh run rerun <run-id> --failed --debug
```

For all runs, set the **variables** `ACTIONS_STEP_DEBUG` and `ACTIONS_RUNNER_DEBUG` to `true`. Delete them when you're done.

!!! danger "Debug logs can show more than you want"
    Everyone who can read the repository can read the logs. In a public repository, that's everyone. **Never print all variables** with `env`, `printenv` or `toJSON(secrets)`. Print only one value that you know isn't secret.

The log of the runner itself is in the ZIP file, in the folder `runner-diagnostic-logs`:

```bash
gh api repos/OWNER/REPO/actions/runs/<run-id>/logs > logs.zip
```

## OIDC Doesn't Work

1. Does the job have `id-token: write`? If you set `permissions` for the **job**, the ones at the top don't count.
2. What does GitHub send?

```bash
gh api repos/OWNER/REPO/actions/oidc/customization/sub
```

3. Build the text yourself: the prefix, then `:environment:<name>` if the job has an environment. If not, `:ref:refs/heads/<branch>`, or `:pull_request`.
4. Compare it with the rule in the cloud, letter by letter. In AWS, CloudTrail shows the `sub` that came: search for `AssumeRoleWithWebIdentity`.
5. Was the repository made, renamed or moved after 15 July 2026? Then it has [ID numbers](../../security/authentication/index.md#sign-in-to-a-cloud-without-a-key).

**Don't make the rule wide with `*` to test it.** That opens your cloud account.

## A Secret Seems Wrong

You can't look at it. Check that it's there, without showing it:

```yaml
- run: echo "Length ${#API_TOKEN}"
  env:
    API_TOKEN: ${{ secrets.API_TOKEN }}
```

- `0`: the job doesn't get it. See [A Secret Is Empty](../common-issues/index.md#a-secret-is-empty)
- One more than you expect: there is a line break at the end. Set it again with `printf '%s'`, or type it in

Remove this step afterwards.

## Your Own Runner

```bash
cd <runner-folder>
sudo ./svc.sh status
sudo journalctl -u "$(cat .service)" --since "1 hour ago" --no-pager
ls -t _diag | head
```

| File in `_diag` | What it shows |
|---|---|
| `Runner_*.log` | The connection to GitHub, and updates |
| `Worker_*.log` | One file for each job |

Then test the network: [Ports](../../architecture/ports.md#verify).

*Lost communication with the server* usually means that the machine had no memory or CPU left, or that it was switched off:

```bash
free -h
sudo journalctl -k --since "2 hours ago" | grep -i 'out of memory'
```

## Make It Small

If you still don't see it, copy the workflow to a branch in a **test repository**. Remove steps until the error goes away. The last step that you removed is the reason. Take out all parts that deploy first.

## Verify

- [ ] A new run is green
- [ ] The debug variables, and your test steps, are gone

## See also

- [Common Issues](../common-issues/index.md)
- [Error messages](../known-issues.md)
- [GitHub: debug logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/enable-debug-logging)
