---
tags:
  - security
description: "How to secure workloads, nodes, networks and images, with safe ways to test each change."
---
# OpenShift — Hardening

<div class="kb-summary">
How to secure workloads, nodes, networks and images, with safe ways to test each change.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

scan_or_review: "Scan or review" {shape: rectangle}
test_one_change: "Test one change" {shape: rectangle}
check_which_nodes_reboot: "Check which nodes reboot" {shape: rectangle}
get_approval: "Get approval" {shape: rectangle}
roll_out_and_check_again: "Roll out and check again" {shape: rectangle}

scan_or_review -> test_one_change
test_one_change -> check_which_nodes_reboot
check_which_nodes_reboot -> get_approval
get_approval -> roll_out_and_check_again
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

## Security Context Constraints

Use the most restrictive SCC the app works with. See
[SCCs](../access-control/index.md#security-context-constraints-scc) before you give it more
access. These pod settings are a good place to start:

```yaml
spec:
  securityContext:
    runAsNonRoot: true
    seccompProfile:
      type: RuntimeDefault
  containers:
  - name: app
    image: registry.example.com/team/app@sha256:<digest>
    securityContext:
      allowPrivilegeEscalation: false
      capabilities:
        drop: ["ALL"]
```

## RHCOS Node Hardening

Change node settings through OpenShift, not by signing in and editing files. If a file no
longer matches the machine config, the node can be marked **degraded**.

!!! danger "Most machine config changes reboot nodes"
    OpenShift usually **cordons, drains and reboots every node in the pool**. Custom
    pools can update **at the same time** as the worker and control plane pools. Test the
    change on a small custom pool, check your disruption budgets, and get approval for the
    reboots.

```bash
# Check the pools before and after. UPDATED should be True, and the other two False
oc get mcp -o custom-columns='NAME:.metadata.name,UPDATED:.status.conditions[?(@.type=="Updated")].status,UPDATING:.status.conditions[?(@.type=="Updating")].status,DEGRADED:.status.conditions[?(@.type=="Degraded")].status'
oc get nodes
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/machine_configuration/machine-config-index
```

Choose a setting from [Red Hat's machine config guide](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/machine_configuration/machine-configs-configure).
Don't turn on IP forwarding or copy kernel settings from another cluster.

## Compliance Operator

Scan first, and read what each fix does. **Don't apply every fix in a loop.** Some fixes
depend on others, and a machine config fix **reboots every node in its pool**. Undoing one
can reboot them again.

```bash
oc get compliancesuite -n openshift-compliance
oc get compliancecheckresult -n openshift-compliance
oc get complianceremediations -n openshift-compliance
oc get complianceremediation <name> -n openshift-compliance -o yaml
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/compliance-operator
```

After testing and approval, apply **one** fix:

```bash
oc -n openshift-compliance patch complianceremediations/<name> --patch '{"spec":{"apply":true}}' --type=merge
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/compliance-operator
```

Wait for the pool to finish, test your apps, then **scan again**. To reduce reboots, you can
pause a pool while you apply several tested fixes. **Resume it afterwards.** A scan with no
failures doesn't prove the cluster is secure.

## Pod Security Admission Labels

OpenShift checks SCCs **and** pod security admission, and a pod must pass both. By default,
the cluster enforces `privileged`, and uses `restricted` for warnings and audits. The
warning and audit labels usually update automatically. Changing one by hand **stops those
updates for that label**.

Check for problems before you enforce a stricter level. `--dry-run=server` doesn't save
the label:

```bash
oc get namespace <project> --show-labels
oc label namespace <project> pod-security.kubernetes.io/enforce=restricted --overwrite --dry-run=server

# After you fix and test the workloads
oc label namespace <project> pod-security.kubernetes.io/enforce=restricted --overwrite
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/authentication_and_authorization/understanding-and-managing-pod-security-admission
```

The new label applies when pods are created, so a pod that's already running may fail to
start **the next time it's replaced**. Redeploy the app in a test project first. Don't
change system namespaces.

## NetworkPolicy Defaults

Policies add together. Once a policy selects a pod for incoming traffic, only traffic
allowed by at least one policy can reach it. Apply and test the allow rules **before**
`deny-by-default`.

```yaml
# allow.yaml: apply this first, in your app's project
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-from-openshift-ingress
spec:
  podSelector: {}
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          policy-group.network.openshift.io/ingress: ""
  policyTypes: [Ingress]
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-from-openshift-monitoring
spec:
  podSelector: {}
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          network.openshift.io/policy-group: monitoring
  policyTypes: [Ingress]
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-same-namespace
spec:
  podSelector: {}
  ingress:
  - from:
    - podSelector: {}
  policyTypes: [Ingress]
```

```yaml
# deny.yaml: apply this after you've checked the allow rules
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: deny-by-default
spec:
  podSelector: {}
  ingress: []
```

```bash
# Check that the ingress namespace has the label that the rule uses
oc get namespace -l policy-group.network.openshift.io/ingress

oc apply -f allow.yaml -n <project>
oc describe networkpolicy -n <project>

# After you've checked the allow rules
oc apply -f deny.yaml -n <project>
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/network_security/network-policy
```

The first check should list `openshift-ingress`. If it doesn't, stop and find out why.
Once any policy selects the pods, **other incoming traffic is already blocked**, even
before you apply `deny.yaml`. If the project runs admission webhooks, also allow traffic
from the API server operator, as in
[Red Hat's guide](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/network_security/network-policy). If an app stops
working, remove **only** the policy you just added. Plan outgoing rules separately, and
allow DNS before you block other outgoing traffic. Don't change the policies in
OpenShift's own namespaces.

## Image Security

- Use image digests (`@sha256:...`). Tags such as `:latest` can point to a new image
- Scan images, and only allow registries you trust. Don't turn off TLS checks to fix a
  pull error. Add the registry's CA instead
- Before you automate image cleanup, check which images you need for rollbacks. See
  [image cleanup](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/building_applications/pruning-objects)
- Test [signature checks](../encryption/index.md#image-signature-verification) on a small
  scope first

## Audit Logging

| Profile | What it records |
|---|---|
| `Default` | Metadata only, plus request bodies for OAuth access token requests |
| `WriteRequestBodies` | Metadata for every request, plus bodies for write requests |
| `AllRequestBodies` | Metadata for every request, plus bodies for **read and write requests**. Uses the most resources |
| `None` | Nothing. **Not recommended** |

`Secret`, `Route` and `OAuthClient` requests are only logged as metadata. The other request
bodies might still contain private data, so protect the logs. Changing the profile starts
a rollout of the API server pods.

```bash
oc get apiserver cluster -o jsonpath='{.spec.audit}{"\n"}'
oc adm node-logs --role=master --path=kube-apiserver/
oc adm node-logs <node> --path=kube-apiserver/audit.log | jq 'select(.user.username == "<username>")'
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/audit-log-view
```

Other logs are in `openshift-apiserver/`, `oauth-apiserver/` and `oauth-server/`. To change
the profile, see [audit log policy](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/audit-log-policy-config).

## Hardening checklist

This isn't the CIS Benchmark, and it doesn't replace a compliance scan.

- [ ] Named admins can sign in, and the admin kubeconfig is protected
- [ ] `kubeadmin` is removed only after the
      [separate sign-in test](../authentication/index.md#post-setup-remove-kubeadmin)
- [ ] `cluster-admin` access and powerful SCCs are reviewed regularly
- [ ] etcd encryption is complete in **all three checks**, and its backups and keys are
      stored separately
- [ ] Each app has tested network rules, including DNS before outgoing traffic is blocked
- [ ] Stricter pod security levels are tested before they're enforced
- [ ] Audit logs are on, protected and copied to another system
- [ ] Every node change has a reboot plan
- [ ] Project creation is limited **and** its automatic updates are off, if your policy
      needs this

---

## See also

- [OpenShift — Access Control](../access-control/)
- [OpenShift — Authentication](../authentication/)
- [OpenShift — Health Checks](../../operations/health-checks/)
