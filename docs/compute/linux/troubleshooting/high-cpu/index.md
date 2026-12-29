---
tags:
  - linux
  - troubleshooting
search:
  boost: 1.5
description: "Find out why a Linux server has high CPU or high load: which program, which thread, or a slow disk, and calm it down safely."
---
# High CPU Troubleshooting

<div class="kb-summary">
Find out what keeps the processor busy, and calm it down safely.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: down
a: "Run vmstat"
q: "What is high?" {shape: diamond}
b: "Find the program"
c: "Check the disks"
d: "Ask the host team"
a -> q
q -> b: "us or sy"
q -> c: "wa or b"
q -> d: "st"
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** finding the cause only reads. Stopping a program affects users, so ask its owner first
- **Names:** replace anything in `<angle_brackets>` with your own value

For other systems, see [Windows Server](../../../windows-server/troubleshooting/common-issues/index.md), [MySQL](../../mysql/troubleshooting/common-issues.md) and [PostgreSQL](../../postgresql/troubleshooting/common-issues.md).

## 1. Is It Really the Processor?

```bash
nproc
uptime
vmstat 1 5
```

Load counts programs that run **and** programs that wait for a disk. So a high load with a high `id` (idle) means slow storage, not a busy processor.

| Column in `vmstat` | High means |
|---|---|
| `us` | A program is busy |
| `sy` | The kernel is busy, often with the network, disks or many small tasks |
| `wa` | Programs wait for a disk. See [Slow disks](../common-issues/index.md#slow-disks) |
| `st` | The virtualization host gives this server too little time |

A busy processor isn't always a problem. If users don't notice, it may just be working hard.

## 2. Which Program?

```bash
top -b -n1 -o %CPU | head -20
pidstat 1 5
```

In `top`, 100% is **one** processor, so a program can show 400%.

```bash
ps -o pid,ppid,user,lstart,etime,cmd -p <process_id>
systemctl status <process_id>
```

These show who started it, when, and which service it belongs to.

If you don't know the program, stop and think of **malware**, above all if it runs from `/tmp` or `/dev/shm`. Don't kill it. Call the security team first.

## 3. What Is It Doing?

Which thread?

```bash
top -H -b -n1 -p <process_id> | head -20
```

Which part of the program, or of the kernel?

```bash
perf top -p <process_id>
```

For **Java**, take three thread dumps, ten seconds apart:

```bash
jcmd <process_id> Thread.print > /tmp/threads-1.txt
```

Look for the busy thread's number after `nid=`. Older Java versions show it in hexadecimal: `printf '%x\n' <thread_id>` converts it. If the garbage collector's threads are the busy ones, Java probably needs more memory.

`strace` slows a program down a lot. Don't use it on a busy production service without asking.

## 4. What Changed?

```bash
journalctl --since "<start_time>" --until "<end_time>" -p warning
systemctl list-timers --all
dnf history | head
```

Backups, virus scans and scheduled jobs are common causes. Is it at the same time each day?

## 5. Calm It Down

From the gentlest to the hardest:

1. Give it less priority:

    ```bash
    renice -n 10 -p <process_id>
    ```

2. Limit a service, until the next restart of the server. `200%` means two processors:

    ```bash
    systemctl set-property --runtime <service> CPUQuota=200%
    ```

3. Restart the service. See [Service restart](../../operations/runbooks/service-restart.md). Save the thread dumps first, because a restart removes the evidence.
4. Stop one program. `kill` lets it finish its work:

    ```bash
    kill <process_id>
    ```

Use `kill -9` only as the last step, and **never on a database**.

## When to Escalate

- You can't find the program
- `sy` stays high with no clear cause. That can be a driver or a kernel problem
- The service gets busy again after each restart
- You think it's malware

Collect the data first. See [Escalation](../escalation/index.md).

## Verify

- `vmstat 1 5` looks like a normal day again
- Users say that it's fast
- You removed any temporary limit: `systemctl show <service> -p CPUQuotaPerSecUSec` says `infinity`

## See also

- [Common issues](../common-issues/index.md)
- [Diagnostics](../diagnostics/index.md)
- [Health checks](../../operations/health-checks/index.md)
