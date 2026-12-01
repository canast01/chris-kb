---
tags:
  - troubleshooting
search:
  boost: 1.5
description: "What to collect, how to protect it, and how to open a Red Hat Support case."
---
# OpenShift — Escalation

<div class="kb-summary">
What to collect, how to protect it, and how to open a Red Hat Support case.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

protect_the_cluster: "Protect the cluster" {shape: rectangle}
record_the_impact_and_time: "Record the impact and time" {shape: rectangle}
collect_the_right_data: "Collect the right data" {shape: rectangle}
check_it_for_secrets: "Check it for secrets" {shape: rectangle}
open_and_update_the_case: "Open and update the case" {shape: rectangle}

protect_the_cluster -> record_the_impact_and_time
record_the_impact_and_time -> collect_the_right_data
collect_the_right_data -> check_it_for_secrets
check_it_for_secrets -> open_and_update_the_case
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

## When to contact Red Hat

Contact Red Hat Support **before** a risky change if:

- etcd has lost quorum, or you may need to restore it
- The API or a key operator isn't available
- An update won't finish. **Rolling back isn't supported**
- Admin credentials may be exposed, or nobody can sign in
- You might need to delete a control plane machine, or force a change

Your agreement sets the support hours, severity levels and response times. Check it, or ask
Red Hat. The old response-time table had no source, so it was removed.

## Red Hat Support Case Checklist

Include:

1. What's happening, how it affects the business, and what should happen
2. When it started, including the time zone, and how often it happens
3. The exact OpenShift version, platform and cluster ID
4. What changed before the problem started
5. Full error messages, and the affected nodes and projects
6. What you've tried, and what happened
7. A safe way to test the problem, if there is one

```bash
oc get clusterversion
oc get clusterversion -o jsonpath='{.items[].spec.clusterID}{"\n"}'
oc get infrastructure cluster -o jsonpath='{.status.platform}{"\n"}'
oc get nodes -o wide
oc get clusteroperators
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/getting-support
```

Then collect a [must-gather](../diagnostics/index.md#must-gather). If a command fails,
include its exact error. Don't delay an urgent case while you wait for it to finish.

## Knowledge Base Search

Search Red Hat's Knowledgebase for the exact error and your version. Check that an article
matches your platform and problem before you try it, and don't use its commands without
a risk review.

## SOS Report (Per Node)

Collect one **only if Red Hat Support asks for it** or it's needed to investigate the node.
Do one node at a time. Don't run reports on every control plane node at once.

```bash
oc debug node/<node>

# Inside the debug session
chroot /host
toolbox

# Inside toolbox. Enter the case number when asked
sos report -k crio.all=on -k crio.logs=on -k podman.all=on -k podman.logs=on
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/gathering-cluster-data
```

Note the filename and checksum shown. Leave the session, then copy the exact file. Compare
its checksum before you upload it:

```bash
umask 077
oc debug node/<node> -- bash -c 'cat /host/var/tmp/<sos-file>' > <sos-file>
echo "Result: $?"
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/support/gathering-cluster-data
```

RHCOS is managed by OpenShift, so don't use `dnf` to install tools on the node.

## Escalation Path

1. Make the cluster safe, and contact your incident lead.
2. Open a case with the checklist above.
3. For an urgent problem, use the contact method in your support agreement.
4. If the impact changes, update the case and ask for it to be reviewed.
5. Agree each risky step, who will do it, and when to stop.

## What NOT to Send

| Don't send | Why |
|---|---|
| Passwords, tokens, pull secrets or kubeconfigs | Someone could use them to sign in |
| Private keys or etcd encryption keys | They can expose traffic or data |
| **etcd backups** | They can include cluster secrets. Send them only if Red Hat asks and your security team approves |
| Customer or personal data | Private and may be regulated |

Check must-gather, inspect, SOS and packet capture files yourself. A keyword search
**can't prove that a file has no secrets**, and it can print the ones it finds. Only use
Red Hat's approved upload method.

## Pre-Escalation Triage Checklist

- [ ] You've checked which cluster you're on
- [ ] You've saved the [health check](../../operations/health-checks/index.md#run-this-routine)
      result, including `UNKNOWN`
- [ ] You've saved logs and events before restarting anything
- [ ] You've listed recent changes and checked alerts
- [ ] You know when the last good etcd and app backups were taken
- [ ] You haven't forced, deleted or restored anything without approval

## Useful Commands for Case Updates

```bash
date -u
oc get clusteroperators
oc get nodes
oc get mcp
oc get events -A --sort-by=.lastTimestamp
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

Compare these results with the last update, and include anything new. If a command fails,
send its error and the time.

## Verify resolution

- Your app's users confirm that it's fixed
- The health check returns `0`, and you've reviewed the alerts
- Red Hat's actions and your final checks are recorded in the case
- You've removed temporary access and safely deleted old support files

---

## See also

- [OpenShift — Diagnostics](../diagnostics/)
- [OpenShift — Common Issues](../common-issues/)
