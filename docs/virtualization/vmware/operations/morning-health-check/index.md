---
tags:
  - operations
  - vmware
  - vcenter
  - esxi
  - vsan
  - nsx
  - vsphere-8
search:
  boost: 2
description: "A morning routine for vCenter, ESXi, vSAN, NSX and monitoring, mostly with clicks. Every step only reads."
---
# Morning Health Check

<div class="kb-summary">
Look at vCenter, the hosts, vSAN, NSX and monitoring at the start of your shift.

*Applies to: vSphere 8.0*
</div>

Prefer commands? Use the [Daily Health Check](../health-checks/daily-health-check.md) instead. You don't need both.

```d2
direction: right

v: "1. vCenter"
e: "2. ESXi"
s: "3. vSAN"
n: "4. NSX"
m: "5. Monitoring"
l: "Shift log"
v -> e -> s -> n -> m -> l
```

If vCenter is down, stop and go to [vCenter Outage](../runbooks/vcenter-outage.md). You can't trust the other checks without it.

## Before you begin

- **Access:** a read-only role in vCenter and NSX, and SSH to vCenter
- **Know what's planned:** changes last night, and hosts in maintenance

## 1. vCenter

Sign in to the vSphere Client, and look at the red alarms. Then, with SSH:

```bash
service-control --status --all
```

You get two lists, `Running` and `Stopped`. These are normally stopped if you don't use them: `vmcam`, `vmware-imagebuilder`, `vmware-netdumper`, `vmware-rbd-watchdog` and `vmware-vcha` ([KB 328009](https://knowledge.broadcom.com/external/article/328009)).

**Backup:** open `https://<vcenter>:5480`, then **Backup**. The newest one should be from the last 24 hours, without an error. If it failed, read the log ([KB 415665](https://knowledge.broadcom.com/external/article/415665)):

```bash
tail -50 /var/log/vmware/applmgmt/backup.log
```

**Get help if** a service you need is stopped, or there's no good backup.

## 2. ESXi

Open **Hosts and Clusters**, and select each cluster:

- [ ] All hosts are connected, and none is in maintenance mode by surprise
- [ ] HA is on, and shows no warning
- [ ] DRS is on, as you set it up

If a host has a time problem, sign-in and logs go wrong. On that host:

```bash
esxcli system ntp get
ntpq -pn
```

- The first command must say `Time Synchronized: true`
- In the second, `reach` is **377** when the last eight checks worked, and `offset` is the time difference in **milliseconds** ([KB 312204](https://knowledge.broadcom.com/external/article/312204))
- After a restart, wait 10 to 15 minutes before you judge it ([KB 452978](https://knowledge.broadcom.com/external/article/452978))

**Get help if** a host is disconnected: [Host Disconnected](../troubleshooting/host-disconnected.md).

## 3. vSAN

- [ ] **Monitor → vSAN → Skyline Health:** nothing red
- [ ] **Monitor → vSAN → Resyncing Objects:** empty, or getting smaller
- [ ] **Monitor → vSAN → Capacity:** the chart isn't yellow or red

Or on any host in the cluster:

```bash
esxcli vsan health cluster list
esxcli vsan debug object health summary get
esxcli vsan debug resync summary get
```

- The first command shows **green** for each test. For details of one test: `esxcli vsan health cluster get -t "<test name>"`
- In the second, all objects are in the `healthy` row, and `inaccessible` is **0** ([KB 326551](https://knowledge.broadcom.com/external/article/326551))
- In the third, `Total Number Of Resyncing Objects` is **0**, or falls each time you look

**Get help now if** objects are `inaccessible`. Don't restart hosts: [vSAN Degraded Objects](../runbooks/vsan-degraded-objects.md).

## 4. NSX

- [ ] **System → Appliances:** the cluster is `STABLE`, and all managers are there
- [ ] The Edge nodes are up
- [ ] The Tier-0 gateway's BGP neighbours are established

Do you want to notice firewall changes? Count the policies, and compare with yesterday:

```bash
CA=/path/to/nsx-ca.pem  # never skip the check with -k
# curl asks for the password, so it stays out of your history
curl -s --cacert "$CA" -u <read-only-user> \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/security-policies" |
  python3 -c 'import sys, json; print("Policies:", json.load(sys.stdin)["result_count"])'
```

The count doesn't show changed rules. The NSX audit log does.

## 5. Monitoring

In Aria Operations, called **VCF Operations** from version 9:

- [ ] No new critical alerts
- [ ] It still collects data from vCenter, vSAN and NSX
- [ ] Logs still arrive

## Shift Log

```text
Date and time:            Name:
1. vCenter      OK / problem:
2. ESXi         OK / problem:
3. vSAN         OK / problem:
4. NSX          OK / problem:
5. Monitoring   OK / problem:
Ticket:
```

## Verify

- [ ] All five parts are in the log
- [ ] Every problem has a ticket, and the next shift knows about it

## See also

- [Alert Review](../health-checks/alert-review.md)
- [Runbooks](../runbooks/index.md)
- [Troubleshooting](../troubleshooting/index.md)
