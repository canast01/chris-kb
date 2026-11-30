---
tags:
  - operations
description: "Common oc commands, with the ones that change the cluster clearly marked."
---
# OpenShift — CLI Reference

<div class="kb-summary">
Common oc commands, with the ones that change the cluster clearly marked.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

check_the_cluster: "Check the cluster" {shape: rectangle}
choose_the_project: "Choose the project" {shape: rectangle}
read_first: "Read first" {shape: rectangle}
preview_the_change: "Preview the change" {shape: rectangle}
change_one_object: "Change one object" {shape: rectangle}

check_the_cluster -> choose_the_project
choose_the_project -> read_first
read_first -> preview_the_change
preview_the_change -> change_one_object
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

## Authentication & Context

Don't put passwords or tokens in commands. `oc whoami --show-token` prints a token that
**works like a password**, so avoid it.

```bash
# Choose one
oc login https://api.<cluster_name>.<base_domain>:6443 --web
oc login https://api.<cluster_name>.<base_domain>:6443 -u <username>

oc whoami
oc whoami --show-server
oc project <project>
oc projects
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

## Resource Management

```bash
oc get nodes -o wide
oc get clusteroperators
oc get pods -n <project> -o wide
oc describe pod <pod> -n <project>
oc get events -n <project> --sort-by=.lastTimestamp

# Check your changes before you apply them. diff returns 1 if there are differences
oc diff -f manifest.yaml
oc apply -f manifest.yaml --dry-run=server

# This changes the cluster
oc apply -f manifest.yaml
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

`oc get all` **doesn't list every type of object**, so don't use it for backups. Don't
force-delete a pod that uses storage, because it might still be running.

## Resource Watching

```bash
oc get pods -n <project> -w
oc get nodes -w
oc get clusteroperators -w
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

## Patching Resources

This changes one deployment. Preview it first. If GitOps manages the deployment, make the
change there:

```bash
oc patch deployment/<name> -n <project> --type=merge -p '{"spec":{"replicas":3}}' --dry-run=server -o yaml

# This changes the deployment
oc patch deployment/<name> -n <project> --type=merge -p '{"spec":{"replicas":3}}'
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

A JSON merge patch **replaces whole lists**. Don't patch an object's status to hide an
error. To stop new pods being scheduled on a node, use `oc adm cordon`.

## Output Formats

```bash
oc get pod <pod> -n <project> -o yaml
oc get node <node> -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}{"\n"}'
oc get pods -A -o custom-columns='NS:.metadata.namespace,NAME:.metadata.name,NODE:.spec.nodeName'
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

YAML output can include private data, so check it before you share it. Use names in JSON
instead of column numbers in scripts. Check whether `oc` succeeded before you read its
output.

## Labels & Selectors

Check what uses a label before you change it, because it can move workloads or change
network access:

```bash
oc get pods -n <project> -l app=<name>
oc get nodes --show-labels

# These change the node
oc label node <node> <key>=<value>
oc label node <node> <key>-
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

## Logs

```bash
oc logs <pod> -n <project> -c <container> --since=1h
oc logs <pod> -n <project> -c <container> --previous
oc adm node-logs <node> -u kubelet
oc adm node-logs <node> -u crio
oc adm node-logs --role=master --path=kube-apiserver/
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/troubleshooting
```

## Exec and Remote Shell

Commands here can change an app or node, and their output might include secrets. Don't
print environment variables to look for passwords.

```bash
oc exec -it <pod> -n <project> -c <container> -- sh

# This gives you root access to the node. Make changes through OpenShift instead
oc debug node/<node>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

## Administrative Commands

| Task | Where to find the steps |
|---|---|
| Drain a node | [Node maintenance](../procedures/index.md#node-maintenance-procedure) |
| Approve certificate requests | [Check each request](../procedures/index.md#approve-certificate-requests) |
| Give someone access | [Access Control](../../security/access-control/index.md#role-bindings) |
| Update the cluster | [Install & Upgrade](../install-upgrade/index.md#standard-upgrade-procedure) |

## oc adm inspect

```bash
oc adm inspect clusteroperator/<name> --dest-dir=./inspect
oc adm inspect ns/<project> --dest-dir=./inspect
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

**Don't assume this output is safe to share.** Check it for private data first. If a
collection fails, the results may be incomplete.

## must-gather

Follow [the must-gather steps](../../troubleshooting/diagnostics/index.md#must-gather).

## Useful Aliases

This one only lists certificate requests. It doesn't hide errors or approve anything:

```bash
alias oc-csr='oc get csr'
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

Don't use an alias with `grep` as a health check, because a failed command can look like
good news. Use the [health check](../health-checks/index.md#run-this-routine).

## Verify

- `oc whoami --show-server` shows the right cluster
- You've checked the project, and used `-n` with commands that change project objects
- You've checked both the command's result and the object it changed

---

## See also

- [OpenShift — Procedures](../procedures/)
- [OpenShift — Scripts](../scripts/)
- [OpenShift — Health Checks](../health-checks/)
