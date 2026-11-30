---
tags:
  - operations
description: "How to check for update risks, update OpenShift, and what to do if an update fails."
---
# OpenShift — Install & Upgrade

<div class="kb-summary">
How to check for update risks, update OpenShift, and what to do if an update fails.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

check_health_and_risks: "Check health and risks" {shape: rectangle}
back_up_etcd_and_app_data: "Back up etcd and app data" {shape: rectangle}
choose_a_recommended_update: "Choose a recommended update" {shape: rectangle}
start_and_watch_it: "Start and watch it" {shape: rectangle}
check_nodes_and_apps: "Check nodes and apps" {shape: rectangle}

check_health_and_risks -> back_up_etcd_and_app_data
back_up_etcd_and_app_data -> choose_a_recommended_update
choose_a_recommended_update -> start_and_watch_it
start_and_watch_it -> check_nodes_and_apps
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

## Upgrade Flow

To install a new cluster, see [Deploy](../../deploy/index.md). During an update, the Cluster
Version Operator updates the control plane, and the Machine Config Operator updates the
nodes. Pools can update **at the same time**, so don't assume they'll go one after another.

## Channel Selection

| Channel | Use |
|---|---|
| `stable-4.y` | Fully supported. New clusters use it by default. Releases arrive after a delay |
| `fast-4.y` | Fully supported. Releases arrive as soon as they're generally available |
| `eus-4.y` | Even-numbered versions. Mainly for Control Plane Only updates |
| `candidate-4.y` | Early releases that may be unsupported. **Not for production** |

Changing the channel doesn't start an update. Check that it includes the update path you
need.

## Upgrade Prerequisites Checklist

- [ ] You've read the release notes, and checked your apps for removed APIs
- [ ] The [health check](#health-check) returns `OK`, and there are no critical alerts
- [ ] `oc adm upgrade recommend` shows no risks you haven't reviewed
- [ ] You have a **recent etcd backup**, and separate backups of your app data
- [ ] Installed Operators work with the new version
- [ ] Every machine config pool is up to date and **not paused**
- [ ] Nothing has `Upgradeable=False`, which **blocks minor updates**
- [ ] `unsupportedConfigOverrides` isn't set. Ask Red Hat Support before you remove it
- [ ] There's enough spare capacity, and disruption budgets will let nodes drain
- [ ] `maxUnavailable` is still **1** for the control plane pool
- [ ] If you manage cloud credentials manually, they're ready for the new version
- [ ] You've planned which machine health checks to pause, and how to resume them

### Health check

Use [openshift_health.py](../scripts/index.md#openshift_healthpy) with `--minor-update`
for a minor update. Use your own node count:

```bash
python3 openshift_health.py --expect-nodes <number> --minor-update
echo "Result: $?"
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/updating_clusters/understanding-openshift-updates-1
```

Continue only if the result is `0`. `2` means there's a problem. **`3` means a check
couldn't be completed, so don't treat the cluster as healthy.** The script doesn't check
alerts, capacity, removed APIs or update risks.

## Standard Upgrade Procedure

`recommend` is read-only. To check alerts, sign in with a token, not the installer's
certificate-based kubeconfig:

```bash
oc whoami --show-server
oc adm upgrade recommend
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/updating_clusters/preparing-to-update-a-cluster
```

List the machine health checks, and decide which ones to pause. Some don't need it. Don't
change any that were already paused:

```bash
oc get machinehealthcheck -n openshift-machine-api
oc -n openshift-machine-api annotate mhc <name> cluster.x-k8s.io/paused=""
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/updating_clusters/performing-a-cluster-update
```

After approval, choose an exact version from the recommended list:

```bash
oc adm upgrade channel <channel>

# Check the recommendations again after you change the channel
oc adm upgrade recommend
oc adm upgrade --to=<version>
oc adm upgrade status
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/updating_clusters/performing-a-cluster-update
```

After **everything** is updated and healthy, resume **only** the health checks you paused:

```bash
oc -n openshift-machine-api annotate mhc <name> cluster.x-k8s.io/paused-
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/updating_clusters/performing-a-cluster-update
```

!!! danger "Don't force an update"
    `oc adm upgrade --force` skips release verification and other checks, and **puts the
    cluster at risk**. `--allow-not-recommended` accepts known risks, so use it only after
    you've read and tested them, with approval.

## Upgrade Command Reference

| Command | What it does |
|---|---|
| `oc adm upgrade` | Shows the version and available updates |
| `oc adm upgrade recommend` | Shows risks and recommended updates. Read-only |
| `oc adm upgrade status` | Shows progress. Read-only. Doesn't support hosted control planes |
| `oc adm upgrade channel <channel>` | **Changes the channel** |
| `oc adm upgrade --to=<version>` | **Starts the update** |

## Pause Worker MachineConfigPool

Pausing a pool stops **all** machine config changes to its nodes, not only updates. You
can't pause the `master` pool. Use this only with a Red Hat procedure, and keep a list of
the pools you paused:

```bash
oc get mcp
oc patch mcp/<pool> --type merge --patch '{"spec":{"paused":true}}'

# When Red Hat's procedure says to. This can start reboots
oc patch mcp/<pool> --type merge --patch '{"spec":{"paused":false}}'
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/updating_clusters/performing-a-cluster-update
```

If you leave a pool paused, **later minor updates are blocked** and some maintenance
stops.

## Control Plane Only updates (formerly EUS-to-EUS)

This is only for moving between **even-numbered** minor versions, such as 4.20 to 4.22.
You still update through the odd-numbered version, but you pause the non-control-plane
pools to reduce reboots. Update `oc` to the target version before each step, and wait for
each update to finish. If there's a problem in the middle, you may have to finish updating
the other nodes to the odd-numbered version first. Follow
[Red Hat's steps](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/updating_clusters/performing-a-cluster-update).

## Multi-Hop Upgrade

Update **one minor version at a time**, and don't skip any. Choose each version from
`recommend`, because not every patch number is available. Take a new backup and repeat the
checks before each update. If no path is listed, don't use `--force` to get around it.

## OCP Version Lifecycle

4.22 uses Kubernetes 1.35, and OpenShift 5.0 is also available. Check the
[lifecycle page](https://access.redhat.com/support/policy/updates/openshift) for your
version's dates and support terms.

| Version | Support |
|---|---|
| Even-numbered 4.x, from 4.14 | Extended Update Support (EUS) brings the total to **24 months**. An add-on (Additional EUS Term 2) can extend it to 36 months |
| 5 and later | **Every minor release** gets 12 months of full support, then 12 months of maintenance. Some can get longer under the Extended Life Cycle (ELC) program |

Read the
[4.22 release notes](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/release_notes/ocp-4-22-release-notes) before you update.

## If an update fails

!!! danger "You can't roll back"
    **Rolling back to an earlier version isn't supported.** Red Hat says etcd restores
    aren't a rollback option. If an update won't finish, contact Red Hat Support. Don't
    edit an operator's status to hide the error.

```bash
oc adm upgrade status
oc get clusterversion version -o yaml
oc get clusteroperators
oc get mcp
oc adm must-gather
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/updating_clusters/troubleshooting-a-cluster-update
```

## Verify

- `oc adm upgrade status` shows that the update has finished
- The health check returns `0` with the right node count, and every node has the expected
  version
- All your planned pools are resumed, and so are the health checks you paused
- There are no new critical alerts, and your apps and their data work
- You've taken a new etcd backup for the **new** version

---

## See also

- [OpenShift — Health Checks](../health-checks/)
- [OpenShift — Common Issues](../../troubleshooting/common-issues/)
- [OpenShift — Procedures](../procedures/)
