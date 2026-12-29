---
tags:
  - github-actions
  - security
description: "How GitHub protects secrets, when they can still be seen in logs, how to mask values, and how to handle large secrets and artifacts."
---
# GitHub Actions — Encryption

<div class="kb-summary">
How GitHub keeps secrets safe, and how they can still leak.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
y: "You\ntype it in"
g: "GitHub\nstored encrypted"
r: "Runner\nplain text"
l: "Log\nhidden as ***"
y -> g: "encrypted"
g -> r: "only for the job"
r -> l
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- **Access:** write access to the repository
- **Changes:** if you print a secret by mistake, everyone who can read the log can see it
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

## What GitHub Does

- Your browser or `gh` encrypts a secret **before** it sends it. GitHub stores it encrypted
- Nobody can read it again, not even you
- The job gets it as **plain text**. All steps and actions in this job can reach it
- All traffic uses HTTPS

## `***` Isn't Enough

GitHub replaces the **exact text** of a secret with `***`. It can miss it if:

- a program changes it, for example to Base64, or splits it into lines
- the secret is JSON, XML or YAML, and only a part of it is printed
- the job **makes** the value itself. GitHub doesn't know it

Save each password as its own secret, not as one JSON file. Hide a value that you make in the job:

```yaml
- name: Get a short token
  id: token
  run: |
    TOKEN="$(./get-token.sh)"
    echo "::add-mask::$TOKEN"
    echo "value=$TOKEN" >> "$GITHUB_OUTPUT"
```

`add-mask` works only for what comes **after** it. In the next job, the value isn't there: GitHub doesn't pass on outputs that look like a secret.

## Use a Secret the Right Way

```yaml
- run: ./deploy.sh
  env:
    API_TOKEN: ${{ secrets.API_TOKEN }}
```

| Don't | Why |
|---|---|
| `run: ./deploy.sh ${{ secrets.API_TOKEN }}` | Other processes on the machine can see it, and special characters can break the command |
| `run: env` or `printenv` | Prints everything |
| `set -x` in a script with secrets | Prints each command with its values |
| `echo '${{ toJSON(secrets) }}'` | Gives the step **all** secrets |
| A secret in a file that you upload | Everyone who can read the repository can download it |

To check that a secret **exists**, without showing it:

```yaml
- run: '[ -n "$API_TOKEN" ] || { echo "API_TOKEN is empty"; exit 1; }'
  env:
    API_TOKEN: ${{ secrets.API_TOKEN }}
```

## Large Secrets

A secret can have 48 KB. For a certificate file, save it as Base64:

```bash
base64 < <file.pfx> | gh secret set CERT_BASE64
```

Base64 **isn't encryption**. In the job, write it to `$RUNNER_TEMP`, and delete it in a last step with `if: always()`.

## Artifacts and Caches

GitHub encrypts them on its disks, but **everyone who can read the repository can download the artifacts**. In a public repository, that's every person with a GitHub account. If you must pass on something private, encrypt it yourself first.

## If a Secret Was in a Log

Follow [the emergency steps](../../troubleshooting/escalation/index.md#a-secret-was-seen). **Deleting the log isn't enough.** Replace the secret.

## Verify

- [ ] You looked through a real log, also one from a **failed** run, and saw no secret
- [ ] Secret scanning and push protection are on: **Settings > Advanced Security**

## See also

- [Change a secret](../../operations/procedures/index.md#change-a-secret)
- [Authentication](../authentication/index.md)
- [GitHub: secrets](https://docs.github.com/en/actions/reference/security/secrets)
