---
tags:
  - security
description: "How to give users and service accounts only the access they need, and keep projects separate."
---
# OpenShift — Access Control

<div class="kb-summary">
How to give users and service accounts only the access they need, and keep projects separate.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

check_who_needs_access: "Check who needs access" {shape: rectangle}
choose_the_smallest_role: "Choose the smallest role" {shape: rectangle}
limit_it_to_one_project: "Limit it to one project" {shape: rectangle}
test_the_access: "Test the access" {shape: rectangle}
review_it_regularly: "Review it regularly" {shape: rectangle}

check_who_needs_access -> choose_the_smallest_role
choose_the_smallest_role -> limit_it_to_one_project
limit_it_to_one_project -> test_the_access
test_the_access -> review_it_regularly
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

## Built-in ClusterRoles

| Role | Access |
|---|---|
| `cluster-admin` | Everything. A binding in one project gives full control of **that project only** |
| `admin` | Manages a project, but can't change its quota |
| `edit` | Changes most objects in a project, but can't view or change roles or bindings |
| `view` | Sees most objects in a project, but can't view roles or bindings |
| `cluster-reader` | Can read most objects, but can't change them |
| `self-provisioner` | Can create projects |

Don't change the default roles. Be careful with custom roles that include `get` on
`pods/exec`, `pods/*` or `*`, because they also **let people run commands in pods**. See
[RBAC](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/using-rbac).

## Role Bindings

Check the username and project first. Use groups where you can, and limit access to one
project unless the person really needs the whole cluster.

```bash
oc adm policy add-role-to-user view <username> -n <project>
oc adm policy add-role-to-group edit <group> -n <project>
oc adm policy remove-role-from-user view <username> -n <project>

# Who can do this?
oc adm policy who-can get secrets -n <project>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/using-rbac
```

`add-cluster-role-to-user` gives access across **all projects**. Only use it with
`cluster-admin` for approved administrators.

## Custom Role Creation

```bash
oc create role pod-reader --verb=get,list,watch --resource=pods -n <project>
oc create rolebinding read-pods --role=pod-reader --user=<username> -n <project>
oc describe rolebinding read-pods -n <project>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

## Security Context Constraints (SCC)

| SCC | What it allows |
|---|---|
| `restricted-v3` | The most restrictive included SCC. Pods must use a Linux user namespace. It's the default on new installations |
| `restricted-v2` | Drops **all** capabilities, but `NET_BIND_SERVICE` can be added. It doesn't require a read-only root filesystem |
| `nonroot-v2` | Any user ID except root, with limits like those in `restricted-v2` |
| `anyuid` | Any user or group ID, **including root** |
| `hostnetwork` | Host networking. On a control plane node, this workload is **effectively root on the cluster** |
| `hostmount-anyuid` | Host files, with any user ID. Use with caution |
| `privileged` | Everything, including full access to the host. For cluster administration only |

Upgraded clusters can have different defaults, so check yours. **Don't change the default
SCCs**, because some updates reset them. Create your own instead. Don't run workloads in
default projects, or set the `openshift.io/run-level` label. See
[SCCs](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/managing-pod-security-policies).

If a pod won't start because of its SCC, **fix the image or pod settings first**. Don't
give it `anyuid` or `privileged` just to clear the error.

```bash
oc get scc
oc get pod <pod> -n <project> -o jsonpath='{.metadata.annotations.openshift\.io/scc}{"\n"}'

# Check which SCC would allow a pod. This doesn't create it
oc policy scc-subject-review -f pod.yaml -n <project>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/managing-pod-security-policies
```

If a workload really needs another SCC, use an RBAC role so the access applies only to that
project. Assigning a user, group or service account **directly** to an SCC works across
the cluster.

```bash
# After security approval. Use a separate service account
oc create role use-<scc> --verb=use --resource=scc --resource-name=<scc> -n <project>
oc create rolebinding use-<scc> --role=use-<scc> --serviceaccount=<project>:<service-account> -n <project>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/managing-pod-security-policies
```

To make sure a workload uses a certain SCC, set `openshift.io/required-scc` in its **pod
template**. Don't add it to a running pod.

## Service Accounts

Give each app its own service account. Don't add access to `default`.

```bash
oc create serviceaccount <service-account> -n <project>
oc adm policy add-role-to-user view -z <service-account> -n <project>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/using-service-accounts
```

See [Token Management](../authentication/index.md#token-management) for tokens.

## Namespace Isolation with NetworkPolicy

Follow the [NetworkPolicy steps](../hardening/index.md#networkpolicy-defaults). Add the
allow rules **before** you block all other traffic, and test them. The ingress label goes
on the **ingress namespace**, not on your app's namespace.

## Project Request Template

Start with OpenShift's own template. A template you write from scratch might leave out the
access the project's creator needs.

```bash
oc adm create-bootstrap-project-template -o yaml > template.yaml

# Edit the file and keep its existing objects. Then load it
oc create -f template.yaml -n openshift-config

# Set spec.projectRequestTemplate.name to the template's name
oc edit project.config.openshift.io/cluster
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/building_applications/projects
```

Create a test project. Check its access, network, quotas and limits, because they affect
**every new project**. A policy that blocks all outgoing traffic also blocks DNS and any
other service without an allow rule.

### Stop users creating projects

Check who uses the binding first. Removing the group isn't enough on its own, because
OpenShift can **add it back**. You must also turn off automatic updates for the binding:

```bash
oc describe clusterrolebinding.rbac self-provisioners
oc adm policy remove-cluster-role-from-group self-provisioner system:authenticated:oauth
oc patch clusterrolebinding.rbac self-provisioners -p '{"metadata":{"annotations":{"rbac.authorization.kubernetes.io/autoupdate":"false"}}}'
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/building_applications/projects
```

Then test it with a normal account. See Red Hat's steps if that group is the binding's
only member.

## Audit Logging

See [Audit Logging](../hardening/index.md#audit-logging) for profiles and logs.

## Audit: Who Has Access

```bash
oc get clusterrolebindings -o wide
oc get rolebindings -n <project> -o wide
oc auth can-i --list --as=<username> -n <project>
oc adm policy who-can use scc/privileged
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/using-rbac
```

`--as` checks access as another user, so you need permission to impersonate them. It might
not include access from their groups, so check those as well. If a command fails, that
doesn't mean nobody has access.

---

## See also

- [OpenShift — Authentication](../authentication/)
- [OpenShift — Hardening](../hardening/)
