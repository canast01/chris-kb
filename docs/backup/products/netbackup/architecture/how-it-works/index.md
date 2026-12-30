---
tags:
  - netbackup
  - architecture
description: "How NetBackup works: primary server, media server, client, catalog, policies, deduplication and what happens during a backup and a restore."
---
# NetBackup — How It Works

<div class="kb-summary">
What the parts of NetBackup do, and what happens during a backup.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

## The Parts

```d2
direction: down
p: "Primary server\npolicies, jobs, catalog"
m: "Media server\nmoves the data"
c: "Client\nyour server"
s: "Storage\ndisk, cloud, tape"
p -> m: "starts the job"
p -> c: "talks to"
c -> m: "data"
m -> s: "writes"
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

| Part | What it does |
|---|---|
| **Primary server** | The brain. It keeps the policies, starts the jobs, and holds the catalog. Older texts call it *master server* |
| **Media server** | Takes the data from clients and writes it to storage. You can have several |
| **Client** | A machine that you protect, with NetBackup software on it |
| **Catalog** | The list of all backups: what, when, and where. **Without it, a restore is very hard** |
| **Web UI** | Where you manage everything: `https://primary.example.com/webui/login` |

## Words You Need

| Word | Meaning |
|---|---|
| **Policy** | What to back up, when, how long to keep it, and where. For one or many clients |
| **Protection plan** | A ready package of schedule and storage. Owners of machines or databases can pick one themselves |
| **Image** | One backup of one client |
| **Storage unit** | The target that you pick in a policy |
| **MSDP** | Storage that saves each block of data only once (deduplication) |
| **SLP** (storage lifecycle policy) | The plan for copies: first here, then there, each with its own keep time |
| **AIR** (Auto Image Replication) | Copies backups to another NetBackup domain, for example at a second site |
| **Status code** | The result of a job. 0 is good, 1 is partly good, anything else is a problem |

## What Happens During a Backup

1. The time in the policy comes. The primary server starts a job
2. It picks a media server and storage
3. The media server connects to the client
4. The client reads its files and sends the data
5. The media server writes the data. With MSDP, it stores only blocks that it doesn't have yet
6. The primary server writes the result into the catalog

For VMware, no software is needed inside the machine. A **backup host** asks vCenter for a snapshot, reads the disks, and deletes the snapshot. See [Integrations](../integrations/index.md).

## The Programs Behind It

You see these names in logs:

| Name | Runs on | Job |
|---|---|---|
| `nbpem` | Primary | Decides which job is due |
| `nbjm` | Primary | Starts and watches jobs |
| `nbrb` | Primary | Hands out storage and drives |
| `bpdbm` | Primary | Looks after the catalog |
| `bprd` | Primary | Takes requests, such as a restore |
| `bpbrm`, `bptm` | Media | Runs one job, and writes the data |
| `bpcd`, `bpbkar` | Client | Takes the connection, and reads the files |
| `spoold`, `spad` | MSDP server | Deduplication |
| PBX | All | The door for all connections: port 1556 |

## When a Backup Is Really Gone

- When its keep time ends, NetBackup removes the backup from the catalog
- MSDP frees the space **later**, not at once. Only blocks that no other backup needs are removed. See [how MSDP removes data](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v95642965-173135000)
- **Never delete files on the storage by hand.** You would break other backups

## See also

- [Design Standards](../design-standards/index.md)
- [Ports](../ports.md)
- [Deploy](../../deploy/index.md)
