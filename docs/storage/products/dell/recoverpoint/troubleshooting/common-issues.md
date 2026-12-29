---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "What to check first when a RecoverPoint copy is behind, paused, or cannot be used."
---
# RecoverPoint — Common Issues

<div class="kb-summary">
What to check first when a copy falls behind, stops, or can't be used.

*Applies to: RecoverPoint 5.x. Some facts come from older guides*
</div>

!!! danger "Don't make it worse"
    - **Don't disable a group.** It deletes the journal, and you lose every earlier moment
    - **Don't fail over to "fix" replication.** It changes which copy is production
    - **Don't delete or format a journal.** If you suspect an attack or damaged data, **pause and call the incident lead**: the journal may hold the last good copy

```d2
direction: down
s: "One group, or many?" {shape: diamond}
one: "Check its copy, journal and test access"
many: "Check RPAs, link and splitters"
j: "Copy behind?" {shape: diamond}
w: "Compare write speed and link speed"
e: "Call Dell Support"
s -> one: "One"
s -> many: "Many"
one -> j
j -> w: "Yes"
j -> e: "No, and still failing"
many -> e: "Not the network"
```

## Before you begin

- **Access:** use your own account, with only the rights you need
- **Guide:** have Dell's guide for your **exact** product and version
- **Approval:** get change approval before you change anything
- **Records:** have an approved list of clusters, groups, copies, journals and owners

## First five minutes

```bash
ssh <cluster-mgmt-ip> -l admin   # or your own CLI user; the prompt is "RPA cluster>"
get_system_status
get_rpa_states
get_splitter_states
get_groups
get_events_log
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

1. **Is production working?** If not, that comes first
2. Did it start after a change to the network, array, VPLEX or ESXi?
3. Is it one group, one site, or everything?
4. When was the last good moment on the copy? **Write it down now**

## What you see

| Problem | Likely cause | Do this |
|---|---|---|
| **Copy falls behind** | More writes than the link can carry, slow journal disks, or a busy RPA | Compare write speed with link speed. See [Diagnostics](diagnostics.md) |
| **High load** | The journal can't take new writes. RecoverPoint tries again by itself first. If it lasts, it **pauses and waits for you** | Find out what's writing so much. Check for image access left on |
| **All groups stopped** | The link between the sites, a firewall change or an expired VPN | Ask the network team. See [Ports](../architecture/ports.md) |
| **One RPA is down** | Hardware, power or network | Its groups should move. Check them, then open a case |
| **Splitter error** | Zoning, masking, or an array upgrade | Check what changed. **Don't remove the splitter** |
| **Fewer earlier moments than before** | The journal is too small, or the app writes more now | See the next section |
| **All earlier moments have gone** | The group did a full copy again, or was disabled | Find out why. **You can't go back past this point** |
| **Writes to a test copy fail** | The image access log is full | End the test, or add journal space |
| **SRM can't fail over a group** | The group isn't set to be managed by SRM | See [Integrations](../architecture/integrations.md) |

## A full journal is normal

The journal **is meant to be full**. When it is, RecoverPoint removes the **oldest** moment to make room. It doesn't stop replication or need a full copy.

It's a problem only if:

- the oldest moment is **newer** than you agreed, or
- new data arrives faster than it can be handled (**high load**)

After a long pause, the changes may be **bigger than the journal**. RecoverPoint then does a long resync, and **you lose the earlier moments**. Add journal space **before** a long pause.

## Verify

- Every group is replicating, and nothing is missing from the list
- The delay is within the agreed limit, and stays there through a busy period
- The oldest moment is as old as you agreed
- You know the cause, and have written it down

## See also

- [Diagnostics](diagnostics.md)
- [Escalation](escalation.md)
- [Health Checks](../operations/health-checks.md)
