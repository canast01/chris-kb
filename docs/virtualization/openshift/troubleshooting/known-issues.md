---
tags:
  - troubleshooting
  - openshift
  - kubernetes
  - known-issues
description: "Common OpenShift symptoms, what to check first, and when to contact Red Hat Support."
---
# Red Hat OpenShift — Known Issues and Error Codes

<div class="kb-summary">
Common OpenShift symptoms, what to check first, and when to contact Red Hat Support.

*Applies to: OpenShift Container Platform 4.22*
</div>
![Red Hat OpenShift — Known Issues and Error Codes](../../../assets/virtualization-openshift-troubleshooting-known-issues.svg)

```d2
direction: down

record_the_exact_symptom: "Record the exact symptom" {shape: rectangle}
check_your_version: "Check your version" {shape: rectangle}
read_events_and_conditions: "Read events and conditions" {shape: rectangle}
search_release_notes_and_articles: "Search release notes and articles" {shape: rectangle}
fix_the_cause_or_escalate: "Fix the cause or escalate" {shape: rectangle}

record_the_exact_symptom -> check_your_version
check_your_version -> read_events_and_conditions
read_events_and_conditions -> search_release_notes_and_articles
search_release_notes_and_articles -> fix_the_cause_or_escalate
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

These are symptoms to look into, **not confirmed bugs**. For known bugs and fixes, read
[the 4.22 release notes](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/release_notes/ocp-4-22-release-notes) or the notes for
your version.

## Cluster Operators

| Symptom | What to check |
|---|---|
| `authentication` is degraded | Its conditions, the OAuth settings, certificates and recent changes. **Don't approve certificate requests in bulk** |
| `kube-apiserver` keeps rolling out | Its conditions, node health and etcd member health |
| `machine-config` is degraded | Each pool's conditions, and any node that doesn't match its settings |

## Networking (OVN-Kubernetes)

| Symptom | What to check |
|---|---|
| Pods can't connect across nodes | UDP 6081 in both directions, MTU, and network policies |
| A pod can't reach a service | Its endpoints and policies, the DNS and network operators, and OVN logs. **Save the logs before you restart anything** |

## Image Registry and Builds

| Symptom | What to check |
|---|---|
| `image-registry` is degraded or unavailable | Its state, storage, access mode and events. Don't replace its storage settings as a quick fix |
| `ImagePullBackOff` | The image, DNS, registry access, CA and pull secret. Don't turn off TLS checks |

## Upgrades

| Symptom | What to check |
|---|---|
| An update won't finish | `oc adm upgrade status`, operators, pools and nodes. Contact Red Hat Support. **You can't roll back** |
| `Upgradeable=False` | Read the condition's message. It blocks **minor** updates. Don't use `--force` |
| A drain gets stuck | Disruption budgets, capacity and storage. Find the cause before you skip a safety check |

---

## See also

- [OpenShift — Common Issues](../common-issues/)
- [OpenShift — Escalation](../escalation/)
