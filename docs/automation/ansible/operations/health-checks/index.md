---
tags:
  - ansible
  - operations
description: "What to check daily, weekly and monthly for Ansible and Ansible Automation Platform, with a ready routine and what a good result looks like."
---
# Ansible — Health Checks

<div class="kb-summary">
A short routine that shows if Ansible still reaches everything and if your secrets are safe.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
d: "Daily\nservers and failed jobs"
w: "Weekly\ndrift and disk"
m: "Monthly\nversions, keys, access"
d -> w -> m
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** the control node, in the project folder
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory

## Run This Routine

```bash
cd <project_folder>
ansible --version
ansible-config dump --only-changed
ansible-playbook playbooks/check-servers.yml -i inventory/prod -e expected_hosts=<number>; echo "exit code: $?"
./scripts/find-plain-secrets.sh inventory
git status --short
```

The two files are on the [Scripts](../scripts/index.md) page. Both were tested.

| Command | Good |
|---|---|
| `ansible --version` | The version of your team, and the right `config file` |
| `ansible-config dump` | Only settings that you know |
| `check-servers.yml` | `All <number> servers are fine`, and exit code 0 |
| `find-plain-secrets.sh` | `0 not encrypted` |
| `git status` | Nothing. Changes that aren't in Git are a warning sign |

**Take the number of servers from your own list, not from the inventory.** If somebody deletes a server from the inventory, Ansible can't miss it.

## Daily

- [ ] No jobs failed since yesterday. If one did, find out why before you start it again
- [ ] All servers answer
- [ ] No job has been running much longer than normal

## Weekly

- [ ] Run your main playbook with `--check` against production. **`changed` should be 0.** If not, somebody changed a server by hand, or a change was never rolled out
- [ ] Enough disk space on the control node: `df -h ~`
- [ ] The backup worked

Send the output of `--check` to a private place. With `--diff`, it can have secrets in it.

## Monthly

- [ ] Your version still [gets security fixes](../../release-notes.md)
- [ ] New versions of the collections: read the changelogs
- [ ] The list of people with access to the control node, Git and the platform is right
- [ ] Certificates don't end in the next 60 days

## Ansible Automation Platform

```bash
curl -sS --fail https://<gateway>/api/gateway/v1/ping/
curl -sS --fail https://<gateway>/api/controller/v2/ping/
```

The second one shows the version, the servers of the platform, and when each one last answered.

In containers, as the user who installed the platform:

```bash
podman ps --all --format "{{.Names}} {{.Status}}"
systemctl --user list-units --type=service --state=failed
df -h
```

On OpenShift:

```bash
oc get pods -n <namespace>
oc get ansibleautomationplatform -n <namespace>
```

| Check | Good |
|---|---|
| Containers or pods | All are `Up` or `Running` |
| Failed services | None |
| **Automation Execution > Infrastructure > Instances** | All are ready, with free capacity |
| Last sync of projects and inventories | Successful |

## See also

- [Diagnostics](../../troubleshooting/diagnostics/index.md)
- [Scripts](../scripts/index.md)
