---
tags:
  - dr
description: "Test how a service behaves when a part fails: how to plan it safely, commands that stop by themselves, and a record template."
---
# Failure Testing

<div class="kb-summary">
Break one thing on purpose and see whether the service survives, as designed. Start on a test system. Only test in production when the same test has passed elsewhere.

*Applies to: Linux with systemd*
</div>

---

## Plan it

```d2
direction: down

h: "Say what should happen\n'One web server stops, users notice nothing'"
s: "Limit it: one system, short time,\na way to stop at once"
r: "Run it and watch\nusers, errors, alerts"
q: "As expected?" {shape: diamond}
n: "Stop, repair, find out why"
b: "Next: a larger test"

h -> s -> r -> q
q -> n: "No"
n -> h: "Test again"
q -> b: "Yes"
```

- [ ] The system is healthy, and no other change is going on
- [ ] You have **another way in**, such as the console, in case the network test locks you out
- [ ] The team on call knows about the test
- [ ] You know the normal values for errors and response time

---

## A process or service stops

```bash
# Crash: kill the main process of one service. Does systemd start it again?
sudo systemctl kill --kill-whom=main --signal=SIGKILL <service>
systemctl status <service>

# Normal stop: does the load balancer send users elsewhere without errors?
sudo systemctl stop <service>
sudo systemctl start <service>
```

systemd only starts a service again if its unit has `Restart=on-failure` or `Restart=always`. Check it with `systemctl show -p Restart <service>`. Older versions call the option `--kill-who`.

---

## Not enough CPU, memory or disk

Each test ends after 60 seconds.

```bash
# CPU
stress-ng --cpu 0 --cpu-load 90 --timeout 60s --metrics-brief

# Memory. Start low: too much makes Linux kill processes, maybe the wrong ones
stress-ng --vm 1 --vm-bytes 50% --timeout 60s

# Disk writes in a test file, which is removed afterwards
fio --name=failtest --filename=/var/tmp/failtest.bin --size=1G --rw=randwrite --bs=4k \
    --ioengine=libaio --direct=1 --iodepth=16 --time_based --runtime=60 --unlink=1
```

!!! danger "Never give fio a disk name such as `/dev/sdb`"
    A write test to a device destroys everything on it. Use a new file name, and check that there's enough free space.

---

## The network is slow or a dependency is gone

First, systemd gets the order to remove the fault after 60 seconds. Only then does the fault start. So it's cleaned up even if you lose your connection.

```bash
# 100 ms delay and 5% loss for 60 seconds, on ALL traffic of this interface, SSH included
sudo systemd-run --on-active=60 --timer-property=AccuracySec=1s tc qdisc del dev <interface> root &&
sudo tc qdisc add dev <interface> root netem delay 100ms loss 5%

# Block one database for 60 seconds
sudo systemd-run --on-active=60 --timer-property=AccuracySec=1s iptables -D OUTPUT -p tcp -d <db-ip> --dport 5432 -j DROP &&
sudo iptables -I OUTPUT -p tcp -d <db-ip> --dport 5432 -j DROP

# Afterwards: is everything normal again?
tc qdisc show dev <interface>
sudo iptables -S OUTPUT
```

If the interface already has its own traffic rules, don't use the first command. It would replace them.

**Look for:** short timeouts, a clear error for the user, retries that wait longer each time, and recovery without a restart.

---

## Other failures worth testing

| Failure | Expected |
|---|---|
| One network cable or switch | Traffic uses the other path |
| One storage path | Multipath continues. See your storage product's page |
| One cluster node or hypervisor host | VMs or services start elsewhere |
| DNS server 1 | Clients use server 2 within a few seconds |
| An expired certificate, on a test system | Monitoring warned long before |
| Full log disk | An alert at 80%, not at 100% |

---

## Record

```text
Test:                    Date:           System:
Expected:
What happened:
Start of fault:          Noticed by monitoring:      Service normal again:
Did users notice?        Did the right alert come?
Result: pass / fail
Actions, with owner and date:
```

---

## Sources

- [systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)
- [systemd-run](https://www.freedesktop.org/software/systemd/man/latest/systemd-run.html)
- [tc-netem](https://man7.org/linux/man-pages/man8/tc-netem.8.html)
- [fio documentation](https://fio.readthedocs.io/en/latest/fio_doc.html)

## See also

- [Recovery Testing](../recovery-testing/index.md)
- [Reliability Engineering](../reliability-engineering/index.md)
