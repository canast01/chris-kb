---
tags:
  - dell
  - operations
description: "RecoverPoint commands: which ones only read, which ones change things, and what to check first."
---
# RecoverPoint CLI Reference

<div class="kb-summary">
RecoverPoint commands, split into those that only read and those that change something.

*Applies to: RecoverPoint. The commands come from the RP4VMs 6.0.3 CLI guide, so check yours*
</div>

```d2
direction: right
ssh: "Sign in with SSH"
read: "Read: safe to start with"
chg: "Change: needs approval"
img: "Image access: can lose data"
ssh -> read
read -> chg: "After you know the cause"
read -> img: "Follow the wizard instead"
```

## Before you begin

- **Access:** use your own account, with only the rights you need
- **Guide:** have Dell's guide for your **exact** product and version
- **Approval:** get change approval before you change anything
- **Records:** have an approved list of clusters, groups, copies, journals and owners

## Sign in

| Way | Use |
|---|---|
| `ssh <cluster-mgmt-ip> -l admin` | The CLI. Use your own user if you have one |
| Sign in as `boxmgmt` | The **Installation Manager** menu, not the CLI |
| Unisphere for RecoverPoint | The web interface for the classic product |
| vSphere plugin | RecoverPoint for VMs |

## Read

These only show information.

| Command | Shows |
|---|---|
| `get_system_status` | Problems in the whole system. **Start here** |
| `get_rpa_states` | Each RPA |
| `get_splitter_states` | Each splitter |
| `get_groups` | Every group |
| `get_group_state group=<name>` | One group, its copies and links |
| `get_group_state output_entity=link` | The links between copies |
| `get_group_statistics group=<name>` | Speed and delay for one group |
| `get_group_settings` | Group settings. Save them before a change |
| `get_images group=<name> copy=<copy>` | Moments you can go back to |
| `get_events_log` | Events |
| `get_cluster_traffic_statistics` | Traffic between clusters |
| `get_versions` | Software versions |
| `get_system_settings` | System settings |
| `get_roles` | Roles and permissions |

```bash
ssh <cluster-mgmt-ip> -l admin   # or your own CLI user; the prompt is "RPA cluster>"
get_system_status
get_rpa_states
get_splitter_states
get_groups
get_group_state group=<group>
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## Change

| Command | What it does | Check first |
|---|---|---|
| `bookmark_image groups=<name> bookmark=<text>` | Names this moment | The group is replicating |
| `pause_transfer group=<name> copy=<copy>` | **Stops sending changes.** The copy gets older | The owner agrees, and you've set an end time |
| `start_transfer group=<name> copy=<copy>` | Starts sending again | The cause is fixed |

!!! danger "Don't disable a group to pause it"
    Disabling a group **deletes its journal**, so you lose every earlier moment. Turning it on again copies everything. Use `pause_transfer` instead.

## Image access

Image access lets a server use a copy. Use **Recovery > Test a Copy** in the web interface, or the vSphere plugin. The wizard shows each choice.

| Command | Risk |
|---|---|
| `set_image_access_mode` | Changes how the open copy works |
| `disable_image_access` | **Can discard everything written to the copy.** Ask the test's owner first |

## The REST API

The old examples were removed. Their addresses **didn't match any source we could check**, and some of them started image access. Use Dell's REST API guide for your version. Begin with calls that only read, on a test system.

## Verify

- You ran the read commands **before and after** the change, and compared them
- No expected group, copy or RPA is missing from the list
- `get_events_log` shows no new problem

## See also

- [Procedures](procedures.md)
- [Health Checks](health-checks.md)
- [Diagnostics](../troubleshooting/diagnostics.md)
