---
tags:
  - dell
  - operations
description: "PowerPath health checks: find dead and missing paths before the last one fails, with read-only commands."
---
# PowerPath — Health Checks

<div class="kb-summary">
Find dead and missing paths before the last one fails. These commands only read.

*Applies to: PowerPath on Linux and Windows*
</div>

```d2
direction: down
l: "Your list of devices and paths"
o: "powermt display dev=all"
c: "Same devices, same paths, all alive?" {shape: diamond}
g: "Good"
b: "Dead or missing: find the cause"
u: "No output: UNKNOWN, not good" {shape: hexagon}
l -> c
o -> c
c -> g: "yes"
c -> b: "no"
c -> u: "can't tell"
```

## Before you begin

- **Access:** use your own account, with `sudo` or Administrator rights only when you need them
- **Guide:** have Dell's PowerPath guide for your **exact** version and operating system
- **List:** have a trusted list of the devices and paths this server should have
- **Testing:** the commands match Dell's PowerPath guides, but **weren't run on a real system**. The older guides we checked cover Linux and versions 5.2 and 5.3, so check your own version

## Run This Routine

```bash
powermt version
powermt check_registration
powermt display
powermt display options
powermt display dev=all
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

| Check | Good | Not good |
|---|---|---|
| `powermt display` | Every adapter is there, with 0 dead paths | A dead path or a missing adapter |
| `powermt display dev=all` | Every device and path on your list, all `alive` | Anything dead or missing |
| Adapters for each device | At least two different numbers under `###` | All paths use one adapter |
| Policy | The [default for the array](procedures.md#change-the-policy) | Something else, and nobody knows why |
| License | Valid | Expired or missing |
| `Errors` column | The same as last time | Going up |

**If a command fails or shows nothing, the result is UNKNOWN.** Treat that as a problem.

## Make your list

Take this record when you know that everything is right, and after every approved change:

```bash
powermt display dev=all > "$(hostname -s)-paths-$(date +%F).txt"
```

```text title="Expected output"
(No output. The file holds the list. Open it, and check that it isn't blank.)
```

## Check for lost connections (Linux)

A path that keeps failing and coming back often has a bad cable or optic. Look in the system log:

```bash
journalctl -k --since "24 hours ago" | grep -iE "emcp|power|link (up|down)"
```

```text title="Expected output"
Any lines show events to look into. No lines could also mean that the search failed.
```

## Check that two tools aren't fighting (Linux)

Linux has its own multipath tool, `multipathd`. Only **one** tool should manage each disk:

```bash
systemctl status multipathd
multipath -ll
```

```text title="Expected output"
With PowerPath in charge, `multipath -ll` shouldn't list the PowerPath disks.
```

If both manage the same disk, **don't stop or reload either one on a live server**. See [Two multipath tools](../troubleshooting/common-issues.md#two-multipath-tools).

## After a restart

Run the routine again and compare it with your list. If paths are missing or dead, find the cause first. **Don't add `powermt restore` to a startup script.**

## See also

- [Procedures](procedures.md)
- [Command reference](cli-reference.md)
- [Common issues](../troubleshooting/common-issues.md)
