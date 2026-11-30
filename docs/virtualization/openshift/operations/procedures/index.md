---
tags:
  - operations
description: "Step-by-step tasks for nodes, machine sets, certificates, pull secrets and node settings."
---
# OpenShift — Procedures

<div class="kb-summary">
Step-by-step tasks for nodes, machine sets, certificates, pull secrets and node settings.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

check_the_cluster_and_target: "Check the cluster and target" {shape: rectangle}
get_approval: "Get approval" {shape: rectangle}
change_one_thing: "Change one thing" {shape: rectangle}
wait_until_it_finishes: "Wait until it finishes" {shape: rectangle}
check_the_cluster_and_apps: "Check the cluster and apps" {shape: rectangle}

check_the_cluster_and_target -> get_approval
get_approval -> change_one_thing
change_one_thing -> wait_until_it_finishes
wait_until_it_finishes -> check_the_cluster_and_apps
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

## Node Maintenance Procedure

Run the [health check](../health-checks/index.md#run-this-routine) first. Make sure there's
enough capacity, and that replicas and disruption budgets can cope with losing the node.
Router, registry and monitoring pods need **at least three** suitable nodes. Back up etcd
before a reboot. **If any command fails, stop.**

```bash
oc get node <node>
oc adm cordon <node>

# Check what would happen. This doesn't evict any pods
oc adm drain <node> --ignore-daemonsets --dry-run=server
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/nodes/working-with-nodes
```

Check that the cordon worked. If the preview looks right, start the drain. Only continue
if it returns `0`:

```bash
oc adm drain <node> --ignore-daemonsets --timeout=10m
echo "Result: $?"
oc get pods -A --field-selector spec.nodeName=<node> -o wide
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/nodes/working-with-nodes
```

DaemonSet and static pods can stay on the node. Find out why any others are still there
before maintenance.

!!! danger "If the drain stops, find out why first"
    These options skip safety checks or delete data. Red Hat's reboot steps use the first
    two. If a disruption budget blocks the drain, they also use the third. **Use them
    only if you understand the effect on every pod and have approval:**

    - `--delete-emptydir-data` **deletes data** in `emptyDir` volumes
    - `--force` deletes pods that nothing manages, and **they won't be created again**
    - `--disable-eviction` **skips disruption budgets**, so an app can go down

    Don't force-delete a stuck database or StatefulSet pod. It may still be running and
    writing data. If the node isn't responding, its apps may **still be writing to shared
    storage**. Make sure it's powered off before you replace them, and get help from Red
    Hat or your storage team.

After maintenance, make sure the node is `Ready` before you let pods run on it again:

```bash
oc get node <node>
oc adm uncordon <node>
oc get node <node>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/nodes/working-with-nodes
```

Check your apps, then run the health check again before you start on another node.

## Delete a node

If the node belongs to a cloud or machine set, **delete or scale down its machine**. Don't
use `oc delete node`. Bare metal has different steps. Don't use these steps for control
plane nodes. See [deleting nodes](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/nodes/working-with-nodes).

## Scale Workers via MachineSet

You can't use these steps on clusters with platform type `None`, and some UPI clusters have
no machine sets. Check your platform first:

```bash
oc get infrastructure cluster -o jsonpath='{.status.platform}{"\n"}'
oc get machinesets.machine.openshift.io -n openshift-machine-api
oc get machines.machine.openshift.io -n openshift-machine-api -o wide
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/machine_management/manually-scaling-machineset
```

To scale up, check your quota, IP addresses and capacity. Add no more than **25 to 50
machines at a time**:

```bash
oc scale --replicas=<number> machinesets.machine.openshift.io <machineset> -n openshift-machine-api
oc get machines.machine.openshift.io -n openshift-machine-api -w
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/machine_management/manually-scaling-machineset
```

!!! warning "Scaling down deletes machines"
    The default policy picks machines **at random**. Choose each one first, and check its
    pods, local data and disruption budgets. Don't scale workers to 0 until the router
    pods have been moved. If the drain gets stuck, find out why instead of skipping it.

```bash
# Mark each machine you want to delete before you scale down
oc annotate machines.machine.openshift.io/<machine> -n openshift-machine-api machine.openshift.io/delete-machine="true"
oc get machines.machine.openshift.io <machine> -n openshift-machine-api -o yaml

# Lower the number only by how many machines you marked
oc scale --replicas=<number> machinesets.machine.openshift.io <machineset> -n openshift-machine-api
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/machine_management/manually-scaling-machineset
```

## Add New MachineSet

Use the full example for **your platform**. Partial examples leave out required settings.
See [machine sets](../../architecture/design-standards/index.md#machineset-design).

## Add Infra Node Role

A label on its own doesn't move any workloads. Plan a separate machine config pool, and
make sure each component tolerates the taint **before** you add it. Follow
[Red Hat's infrastructure node steps](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/machine_management/creating-infrastructure-machinesets).
Check which workloads your subscription allows on these nodes.

## Scale Deployment and Rollout Management

```bash
oc get deployment <name> -n <project>
oc scale deployment/<name> --replicas=<number> -n <project>
oc rollout status deployment/<name> -n <project>
oc rollout history deployment/<name> -n <project>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

Check for an autoscaler or GitOps tool first, because it might change the number back.
Before you undo a rollout, check whether the app's data or database has changed as well.

## Emergency etcd Member Recovery

The right steps depend on what failed. See
[Replace Single etcd Member](../backup-restore/index.md#replace-single-etcd-member).

## Approve certificate requests

1. List the pending requests, and compare them with the machines you expect.
2. Check **who sent each one** and **which node it's for**.
3. Approve client requests first. Then check and approve the serving requests.

```bash
oc get csr
oc describe csr <csr-name>

# Only after you've checked this request
oc adm certificate approve <csr-name>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_bare_metal/user-provisioned-infrastructure
```

Wait for the right number of nodes, and make sure each one is `Ready`. Approve new machines'
client requests **within an hour** of adding the machines. Otherwise, the certificates
rotate and create more requests to check.

!!! warning "Bare metal and other UPI clusters need checked automation"
    If the platform doesn't have the machine API, **you must automatically approve valid
    kubelet serving requests**. Otherwise, `oc exec`, `oc rsh` and `oc logs` can stop
    working. Your method must watch for new requests, **confirm who sent each one, and
    confirm which node it's for**. Don't approve everything in a loop.

    If you turn off an unsafe approval script, put a safe method in place. Until then, keep
    checking for valid requests so none are missed. Red Hat's guide does include a command
    that approves **all pending requests**. Use it only after you've checked every one, and
    check for new requests just before you run it. See
    [the CSR steps](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/installing_on_bare_metal/user-provisioned-infrastructure).

## Certificate Expiry Check

```bash
# This checks only the certificate your browser sees
openssl s_client -connect <console-host>:443 -servername <console-host> </dev/null | openssl x509 -noout -subject -issuer -enddate
oc get clusteroperators
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/certificate-types-and-descriptions
```

If that certificate is valid, others can still have expired. Use alerts too, and check
[what manages each certificate](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/certificate-types-and-descriptions)
before you change one.

## Remove kubeadmin

Test a separate `cluster-admin` sign-in first. **If no other user has `cluster-admin`, you
must reinstall the cluster.** Follow
[the safe steps](../../security/authentication/index.md#post-setup-remove-kubeadmin).

## Image Pull Secret Rotation

`oc set data` replaces the **whole** pull secret file. A file with only the new login
**removes the others**. Keep every registry the cluster needs, and don't print the file. Be
careful with `oc registry login --auth-basic`, because your password will be in the command.

```bash
umask 077
oc get secret/pull-secret -n openshift-config --template='{{index .data ".dockerconfigjson" | base64decode}}' > pull-secret.json
cp -p pull-secret.json pull-secret-before.json

# Update pull-secret.json with your approved tool. This lists only the registry names
jq -e -r '.auths | keys[]' pull-secret.json
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/images/managing-images
```

Make sure every registry is listed, and test the new login separately. After approval:

```bash
oc set data secret/pull-secret -n openshift-config --from-file=.dockerconfigjson=pull-secret.json
oc get mcp
oc get nodes
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/images/managing-images
```

The change goes to every node, but doesn't drain or reboot them. Test image pulls, then
store or delete both files safely. Hosted control planes and cluster ownership changes
have extra steps. See [global pull secrets](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/images/managing-images).

## Certificate Rotation

To replace an ingress or API certificate, use the
[certificate steps](../../security/encryption/index.md#custom-ingress-wildcard-certificate).
Don't remove secret contents or annotations to force OpenShift to renew its own
certificates.

## Apply MachineConfig (OS Configuration)

This usually **drains and reboots every node in the pool**. Use the
[hardening steps](../../security/hardening/index.md#rhcos-node-hardening) to test it and
plan the reboots. For huge pages, use a `Tuned` profile and a separate pool, as in
[Red Hat's guide](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/scalability_and_performance/what-huge-pages-do-and-how-they-are-consumed).

## Verify

- Every command succeeded, and you changed the right cluster and object
- The [health check](../health-checks/index.md#run-this-routine) returns `0` with the
  right node count
- Every changed pool is updated, not degraded, and not left paused by mistake
- Your apps and their data work, and no unexpected certificate requests are waiting

---

## See also

- [OpenShift — Health Checks](../health-checks/)
- [OpenShift — Common Issues](../../troubleshooting/common-issues/)
- [OpenShift — CLI Reference](../cli-reference/)
