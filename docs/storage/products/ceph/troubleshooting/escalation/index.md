---
tags:
  - ceph
  - troubleshooting
description: "How to get help for Ceph: what not to touch, what to collect, and where to ask, with a contract from Red Hat or IBM and without one."
---
# Ceph — Escalation

<div class="kb-summary">
What to leave alone, what to collect, and where to ask for help with Ceph.

*Applies to: Ceph Tentacle and Umbrella, Red Hat Ceph Storage, IBM Storage Ceph*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Stop changing\nthings"
b: "2. Collect"
c: "3. Ask for help"
a -> b -> c
```
## Before you begin

- **Access:** a host with the admin key, and root
- **Which Ceph is it?** From Red Hat, from IBM, a part of OpenShift, or free from ceph.io? That decides who can help
- **Which version?** `ceph versions`. From ceph.io, **Squid (19) got its last update on 28 December 2026**. Plan the change to Tentacle (20) or Umbrella (21) ([source](https://docs.ceph.com/en/latest/releases/))

!!! danger "Logs can contain secrets"
    Logs and reports can hold passwords, keys and customer data. Ask your security team what you may send. Use only the upload of the case, never email, chat or a public tracker. Was a key sent by mistake? Tell the security team at once, and replace the key.

## 1. Don't Make It Worse

| Don't | Do |
|---|---|
| Delete or rebuild a **monitor** | Save its data first. Most of the monitors must run, or nothing works |
| Remove an OSD while data is missing | Try to start it again. It may have the only copy |
| `ceph osd lost`, or `mark_unfound_lost` | Only with support. **The data is then gone** |
| Restart many hosts at once | One at a time. Wait until the data is healthy again |
| `ceph osd set pause` just to look | It stops **all** reading and writing |

**Most monitors are down?** Then `ceph -s` doesn't answer any more. On each monitor host, look at network, disk space and time. Then run `cephadm ls` and `cephadm logs --name mon.<host>`. If they don't come back, get help, and read [Ceph's steps](https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-mon/).

## 2. Collect

```bash
umask 077; mkdir -p ~/case && cd ~/case
ceph versions > versions.txt
ceph -s > status.txt
ceph health detail > health.txt
ceph osd tree > osd-tree.txt
ceph pg dump_stuck > stuck.txt
ceph crash ls > crashes.txt
# For each important crash in this list
ceph crash info <id> > crash-1.txt
# On the host where the service runs
cephadm logs --name osd.<number> -- -n 2000 > osd.txt
```

**Red Hat and IBM also want an sos report** from the hosts with problems:

```bash
sos report --all-logs --mask
```

`--mask` hides names and addresses. It **doesn't** find every secret, so look yourself.

**Ceph in OpenShift (ODF):** use `oc adm must-gather` with the image for your version. Red Hat names it in [its guide](https://docs.redhat.com/en/documentation/red_hat_openshift_data_foundation/).

**Write down the story:** since when, what was changed in the 24 hours before, what you tried, and who is affected.

## 3. Ask for Help

**With a contract:** [Red Hat](https://access.redhat.com/support/cases/) or [IBM](https://www.ibm.com/mysupport/). Is production down? Open the case with severity 1, **and also call**.

Red Hat's times for the first answer ([source](https://access.redhat.com/support/offerings/production/sla)):

| Severity | Standard | Premium |
|---|---|---|
| 1: production is down | 1 hour, in office hours | 1 hour, **day and night** |
| 2: works badly | 4 office hours | 2 hours, day and night |
| 3: small problem | 1 office day | 4 office hours |
| 4: question | 2 office days | 8 office hours |

**Without a contract:**

- The mailing list and chat: [ceph.io, community](https://ceph.io/en/community/connect/)
- Bugs: [tracker.ceph.com](https://tracker.ceph.com/). Not GitHub
- Nobody has to answer. **Everyone can read it**, so no names, addresses or keys

## Verify resolution

- [ ] `ceph -s` shows `HEALTH_OK`, and all PGs are `active+clean`
- [ ] All monitors and OSDs are back
- [ ] `ceph crash ls-new` shows nothing new
- [ ] The programs that use the storage work
- [ ] The cause is written down

## See also

- [Ceph — Diagnostics](../diagnostics/index.md)
- [Ceph — Common Issues](../common-issues/index.md)
