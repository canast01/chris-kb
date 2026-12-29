---
tags:
  - ceph
  - troubleshooting
search:
  boost: 1.5
description: "Collect facts about a Ceph problem: daemon logs, crashes, slow requests, network tests, damaged PGs, and a safe support package."
---
# Ceph — Diagnostics

<div class="kb-summary">
Collect the facts about a Ceph problem without making it worse.

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
direction: down

a: "ceph health detail"
q: "What is it about?" {shape: diamond}
b: "Read its log"
c: "ceph crash ls"
d: "Slow requests:\nceph tell osd.N"
e: "Network test"
f: "ceph pg query"
g: "Save everything.\nRemove secrets"

a -> q
q -> b: "one OSD or\nmonitor"
q -> c: "it crashed"
q -> d: "slow"
q -> e: "OSDs go up\nand down"
q -> f: "a PG"
b -> g
c -> g
d -> g
e -> g
f -> g
```

## Before you begin

- Save the output of `ceph health detail` before you change anything
- Do these commands not answer? Then most monitors are down. Go to [Monitors are down](../common-issues/index.md#most-monitors-are-down)
- **Stop and get help** if data is unavailable, if more than one disk failed, or if you want to use a word like `force`, `zap` or `lost`
- The commands here only read, except in [more details in the log](#more-details-in-the-log)

## Read a log

With cephadm, the logs are [on the server where the part runs](https://docs.ceph.com/en/latest/cephadm/troubleshooting/), in the journal:

```bash
# Where does it run?
ceph orch ps | grep osd.5

# On that server
cephadm logs --name osd.5 -- -n 200
cephadm logs --name osd.5 -- --since "1 hour ago"

# The same with journalctl
journalctl -u ceph-<cluster id>@osd.5 --since "1 hour ago"
```

`ceph fsid` shows the cluster ID. **An older version of this page used `ceph orch daemon logs`. That command doesn't exist.**

Messages from the whole cluster and from cephadm:

```bash
ceph log last 100
ceph log last 100 info cephadm
```

| In the log of an OSD | Meaning |
|---|---|
| `slow request` | The disk, the network or another OSD is slow |
| `heartbeat_check: no reply from` | It can't reach another OSD. Often the network |
| `wrongly marked me down` | It was running, but others couldn't reach it. Often the network or a heavy load |
| `FAILED ceph_assert` | It crashed. Look at `ceph crash ls` |

## Crashes

```bash
ceph crash ls
ceph crash info "$CRASH_ID"      # an ID from the list above
ceph crash stat
```

Compare the text with the [Known Issues](../known-issues.md) and the [Ceph bug list](https://tracker.ceph.com/). When you have saved it, `ceph crash archive <crash-id>` hides the warning. It doesn't solve the problem.

## Slow requests

You can run these from any server with the `ceph` command:

```bash
ceph osd perf
ceph tell osd.5 dump_ops_in_flight       # what it is doing now
ceph tell osd.5 dump_historic_ops        # the slowest ones of the last minutes
ceph tell osd.5 perf dump                # all counters
ceph device ls-by-daemon osd.5           # which disk is it?
```

In `dump_historic_ops`, look at which step took the most time.

## Test the network

```bash
OTHER_SERVER=10.0.1.11      # change this

# Large packets, if you use MTU 9000. Test both networks and both directions
ping -M do -s 8972 -c 20 "$OTHER_SERVER"
ip -s link show <interface>              # errors and dropped packets

# Speed. Start "iperf3 -s" on the other server first
iperf3 -c "$OTHER_SERVER" -t 10
```

- **If the large ping fails but a normal ping works, the MTU is wrong somewhere.** OSDs then go up and down in strange ways
- iperf3 fills the network. Don't run it when the cluster is busy

## A damaged or stuck PG

```bash
ceph pg dump_stuck
ceph pg <pg id> query > pg-query.json
rados list-inconsistent-pg <pool>
rados list-inconsistent-obj <pg id> --format=json-pretty
```

`dump_stuck` accepts only `inactive`, `unclean`, `stale`, `undersized` and `degraded`. For damaged PGs, use `rados list-inconsistent-pg`.

**Don't run `ceph pg repair` yet.** It can keep the damaged copy. Read [Repair an Inconsistent PG](../../operations/procedures/index.md#repair-an-inconsistent-pg).

If the log says that an OSD's own database is damaged, don't start a repair tool. If the other copies are healthy, it's safer to [replace the OSD](../../operations/procedures/index.md#replace-a-failed-osd).

## More details in the log

Use this only for a short time. It can fill the disk of the server and make the OSD slow.

```bash
ceph config set osd.5 debug_osd 10
ceph config set osd.5 debug_ms 1

# Make the problem happen again, save the log, then put it back:
ceph config rm osd.5 debug_osd
ceph config rm osd.5 debug_ms
```

Do it for **one** OSD, not for all of them.

## Collect everything for support

```bash
D=$(mktemp -d ~/ceph-case-XXXXXX)
for c in "versions" "-s" "health detail" "osd tree" "osd df tree" "osd dump" \
         "pg dump_stuck" "df detail" "crash ls" "orch ps" "orch host ls"; do
  ceph $c > "$D/ceph-$(echo "$c" | tr ' ' '-').txt" 2>&1 || echo "FAILED: ceph $c"
done
ls -l "$D"
```

Add the logs of the parts that have a problem. For Red Hat Ceph Storage, also make an `sos report` on the monitor servers and the servers with a problem.

!!! warning "Look for secrets before you send it"
    Logs and settings can hold passwords, keys, names and IP addresses. Read the files, remove what support doesn't need, and use only the upload page of your support company.

## Verify resolution

- The debug settings are gone: `ceph config dump | grep debug` shows nothing that you added
- You wrote down the time of the problem, what changed before it, and what you did

## See also

- [Escalation](../escalation/index.md)
- [Common Issues](../common-issues/index.md)
