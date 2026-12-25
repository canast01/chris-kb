---
tags:
  - servicenow
  - change-management
description: "Deployment procedure for a change window: go or no-go, save the present state, change step by step, test, decide, and a log to copy."
---
# Deployment Procedure

<div class="kb-summary">
The evening of the change: four phases, with a log you can copy.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

g: "1. Go or no-go"
s: "2. Save"
c: "3. Change\nand test"
w: "4. Watch\nand finish"
b: "Go back"

g -> s -> c -> w
c -> b: "time reached"
b -> w
```

## 1. Go or no-go

15 minutes before the start. One *no* is enough to postpone:

- [ ] Change is approved, and you're in the planned window
- [ ] No incident on this service or its neighbors
- [ ] Everybody needed is there and can be reached
- [ ] Access works, including the second way in
- [ ] Last backup is good
- [ ] Monitoring is green. If it's already red, you can't see your own errors later

## 2. Save

Set the change to **Implement**. Then, depending on the system:

```bash
# Linux: configuration, with rights and owners
sudo tar -C / -czpf /root/before-CHG0031234.tgz etc/nginx
sudo tar -tzf /root/before-CHG0031234.tgz | head
rpm -q nginx || dpkg-query -W nginx
```

```bash
# Azure: snapshot of a disk
az snapshot create --resource-group <group> --name before-CHG0031234 --source <disk-id> --incremental true
# AWS: snapshot of a volume
aws ec2 create-snapshot --volume-id <volume-id> --description "before CHG0031234"
```

A snapshot of a running server is like pulling out the power cord: fine for most systems, not enough for a database. There, use its own backup.

Put the server into maintenance in monitoring, **with an end time**.

## 3. Change and test

- Step by step, as in the plan. After each step, look before you go on.
- One types, one reads along and writes the log.
- With several servers: do one completely and test it, then the others.
- **Don't fix other things on the way.** Note them for another change.
- At the agreed time: go on, or [go back](../backout-plan/index.md).

Going back on Linux, for example:

```bash
sudo systemctl stop nginx
sudo mv /etc/nginx "/etc/nginx.failed-$(date +%Y%m%d-%H%M)"
sudo tar -C / -xzpf /root/before-CHG0031234.tgz
sudo nginx -t && sudo systemctl start nginx
```

The failed state is kept so that you can look for the cause later.

## 4. Watch and finish

- Compare with before: [Change Validation](../change-validation/index.md).
- Stay for 30 to 60 minutes. The first quarter of an hour shows most errors.
- End maintenance in monitoring.
- Tell everybody, and inform on-call.
- Snapshots and saved files: delete them after a few days, with a task.

## Log

```text
CHG0031234   Web server 1.26 -> 1.28     types: <name>   writes: <name>

21:45  go: all points yes
22:00  implement, maintenance until 23:30
22:04  configuration saved, 214 files
22:09  web01 out of the load balancer
22:14  web01 updated, configuration test ok
22:21  web01 tested: start page, sign-in, order ok
22:25  web01 back, error rate normal
22:44  web02 finished
23:15  no alerts, maintenance ended, on-call informed
```

Time and result, no novel. If something goes wrong, this log is worth its weight in gold.

## Sources

- [Process a change request](https://www.servicenow.com/docs/r/it-service-management/change-management/t_ProcessAChangeRequest.html)

## See also

- [Maintenance Windows — Execution](../../maintenance-windows/execution/index.md)
- [Change Closeout](../closeout/index.md)
