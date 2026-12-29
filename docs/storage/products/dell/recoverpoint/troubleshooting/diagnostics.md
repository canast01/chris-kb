---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Find where a RecoverPoint problem is: splitter, appliance, link, journal or copy."
---
# RecoverPoint — Diagnostics

<div class="kb-summary">
Follow a write from the server to the copy, and find where it stops.

*Applies to: RecoverPoint 5.x. Some facts come from older guides*
</div>

Follow the path of a write. **Find the first step that fails**, and look there.

```d2
direction: right
s: "1. Splitter"
r: "2. RPA"
l: "3. Link"
j: "4. Journal"
c: "5. Copy"
s -> r -> l -> j -> c
```

## Before you begin

- **Access:** use your own account, with only the rights you need
- **Guide:** have Dell's guide for your **exact** product and version
- **Approval:** get change approval before you change anything
- **Records:** have an approved list of clusters, groups, copies, journals and owners

!!! warning "Keep it read-only"
    Commands that start with `get_` only show information. Don't pause, disable or fail over anything to "see what happens".

## Save the state first

```bash
ssh <cluster-mgmt-ip> -l admin   # or your own CLI user; the prompt is "RPA cluster>"
get_versions
get_system_status
get_rpa_states
get_splitter_states
get_groups
get_group_state group=<group>
get_group_statistics group=<group>
get_events_log
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Do this at **both** sites. Note the time and time zone. **If you can't reach a site, its state is unknown, not healthy.**

## Step 1: Splitter

Is every splitter listed, with no errors?

- **No:** check zoning, masking and recent array, VPLEX or ESXi changes
- If RecoverPoint for VMs uses IP to the splitter, check ports 5042 and 5044
- **Don't remove or detach a splitter.** It can force a full copy

## Step 2: RPA

Is every RPA up, and is the work shared?

- **One is down:** check its power, hardware (or VM) and network. Its groups should be on the others
- **One is much busier:** look for a very busy group on it
- **Time differs between RPAs:** check NTP. Wrong time gives earlier moments the **wrong time**

## Step 3: Link

```bash
ssh <cluster-mgmt-ip> -l admin   # or your own CLI user; the prompt is "RPA cluster>"
get_group_state output_entity=link
get_cluster_traffic_statistics
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

| You see | Likely cause |
|---|---|
| Every link is down | The network, a firewall rule or the VPN |
| Links keep going up and down | Lost packets, or a problem at the provider |
| The link is full all day | Too much data for the link |
| The link is quiet, but the copy is behind | **Not the link.** Go to step 4 |

Give the network team the WAN addresses of both sites, the [ports](../architecture/ports.md) and the exact times.

## Step 4: Journal

- Is image access on? **The copy can't move forward while it is**
- Are the journal disks slow? Look at their response time in the array
- How far back can you go? List the moments:

```bash
ssh <cluster-mgmt-ip> -l admin   # or your own CLI user; the prompt is "RPA cluster>"
get_images group=<group> copy=<copy>
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

A full journal is normal. See [Common Issues](common-issues.md#a-full-journal-is-normal).

## Step 5: Copy

- Are the copy disks slow, or on the same disks as something busy?
- Can **only** the RPAs, and an approved test server, see them?
- Has a server written to the copy outside a test? **Stop, and call Dell Support.** The copy may not be safe to use

## Compare the numbers

Collect these for **the same hour**:

| Number | Where |
|---|---|
| Writes to the group's production disks | The array |
| Data sent over the link | RecoverPoint and the network team |
| Response time of the journal and copy disks | The array at the recovery site |
| Delay (lag) | RecoverPoint |

- **More writes than sent data:** the link or the RPAs can't keep up
- **Sent data keeps up, but the copy is behind:** look at the journal and copy disks

## Collect logs

1. In Unisphere for RecoverPoint, select **Admin > System Analysis Tools > Collect System Information**
2. Choose the time of the problem, and both sites
3. Keep the file private

!!! danger "Check for secrets before you share anything"
    Logs and command output can contain passwords, keys, customer data and details about your systems. Check **all** of it, get approval, and use only Dell's official upload. If you find a secret, **don't send the file. Contact the security team.**

## Verify

- You can name **the step that failed**, and show evidence
- After the fix, every step passes at both sites
- The delay is normal through a busy period

## See also

- [Common Issues](common-issues.md)
- [Escalation](escalation.md)
- [CLI Reference](../operations/cli-reference.md)
