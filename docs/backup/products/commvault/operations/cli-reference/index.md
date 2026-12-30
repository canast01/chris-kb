---
tags:
  - commvault
  - operations
  - cli
description: "The Commvault commands that you need most: sign in with qlogin, look at jobs with qlist, start jobs with qoperation, and control services."
---
# Commvault — Command Line

<div class="kb-summary">
The commands that you need most, with what each one changes.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
l: "qlogin"
q: "qlist\n(looks)"
o: "qoperation\n(does)"
x: "qlogout"
l -> q -> x
l -> o -> x
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a Commvault user with few rights. Root on Linux for the services
- **Changes:** `qlist` only reads. **`qoperation` starts or stops work**
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

## Sign In and Out

```bash
qlogin -cs <commserve> -u <user>
qlogout
```

It asks for the password. **Don't use `-clp`:** then the password is readable in the command, and in your shell's history. A session lasts until it's unused for 14 days, so sign out when you're done. More: [qlogin](https://documentation.commvault.com/11.44/commcell-console/qlogin.html).

## Look

| Command | What it shows |
|---|---|
| `qlist jobsummary` | How many jobs are running, waiting, pending |
| `qlist job` | All active jobs |
| `qlist job -j <job_id>` | One active job, with the reason if it waits |
| `qlist job -js Pending` | Only the pending ones |
| `qlist client` | The servers |
| `qlist mediaagent` | The MediaAgents |
| `qlist library` | The storage libraries |
| `qlist schedule` | The schedules |

**Finished jobs** of one server:

```bash
qlist jobhistory -c <client> -a <agent_type> -b <backup_set> -s <subclient> -js Failed
```

More: [qlist job](https://documentation.commvault.com/11.44/commcell-console/qlist_job.html), [qlist jobhistory](https://documentation.commvault.com/11.44/commcell-console/qlist_jobhistory.html).

**Can the CommServe reach a server?** This writes a report:

```bash
qoperation checkready -c <client> -dt > ready.html
```

## Do

Each of these **starts or changes something**:

| Command | What it does |
|---|---|
| `qoperation drbackup -t Q_FULL` | Starts a full DR backup of the CommServe |
| `qoperation auxcopy -sp <policy> -spc <copy>` | Copies to the second storage |
| `qoperation jobcontrol -o suspend -j <job_id>` | Stops a job for now |
| `qoperation jobcontrol -o resume -j <job_id>` | Lets it go on |
| `qoperation jobcontrol -o kill -j <job_id>` | Ends it. It can't go on |
| `qoperation execute -af <file>.xml` | Does what the file says |

**The XML file** comes from the CommCell Console: set up a task there, and choose **Save As Script**. Read it before you run it.

!!! danger "Commands that delete backups"
    `qoperation agedata -delbyjobid` deletes the backups of a job. There's no way back. Leave it to Commvault support.

Some old commands no longer work. See [the list](https://documentation.commvault.com/11.44/commcell-console/command_line_interface_obsolete_commands.html).

## Services on Linux

```bash
commvault -all list
commvault -all start
commvault -all stop
```

The first line reads. **`stop` ends running jobs on this server.** More: [All service commands](https://documentation.commvault.com/11.44/commcell-console/commands_to_control_services_on_unix_clients.html).

On Windows, use the **Process Manager** from the Start menu.

## Exit Codes

| Code | Meaning |
|---|---|
| 0 | It worked |
| 1 | Wrong option, or one is missing |
| 2 | Any other error |

`0` from `qoperation` often means only: **the job has started.** Look at the job itself for the result.

## REST API

For scripts, the [REST API](https://documentation.commvault.com/11.44/software/getting_started_with_commvault_rest_api.html) is easier than the commands. The address is `https://commandcenter.example.com/commandcenter/api`.

| You want | Call |
|---|---|
| Active jobs | [`GET /Jobs/active`](https://api.commvault.com/docs/latest/api/cv/OpenAPI3/get-active-jobs/) |
| Finished jobs | [`GET /Jobs/History`](https://api.commvault.com/docs/latest/api/cv/OpenAPI3/get-job-history/) |
| MediaAgents | [`GET /V4/mediaAgent`](https://api.commvault.com/docs/latest/api/cv/OpenAPI3/get-media-agents/) |
| Storage pools | [`GET /StoragePool`](https://api.commvault.com/docs/latest/api/cv/Storage/get-storage-pools/) |
| Alerts | [`GET /V4/TriggeredAlerts`](https://api.commvault.com/docs/latest/api/cv/OpenAPI3/get-alerts-triggered/) |

The old `GET /Job` is [deprecated](https://api.commvault.com/docs/latest/api/cv/JobOperations/get-list-of-jobs/). Ready scripts: [Scripts](../scripts/index.md).

## See also

- [Scripts](../scripts/index.md)
- [Health Checks](../health-checks/index.md)
- [Diagnostics](../../troubleshooting/diagnostics/index.md)
