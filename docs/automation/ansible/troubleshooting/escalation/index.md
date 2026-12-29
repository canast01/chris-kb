---
tags:
  - ansible
  - troubleshooting
search:
  boost: 1.5
description: "What to do in an emergency with Ansible, what to collect without sharing secrets, and how to get help from Red Hat or the community."
---
# Ansible — Escalation

<div class="kb-summary">
Stop the damage first. Then collect facts, and ask the right people.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: down
q: "Does a run\ndamage servers now?"
s: "Stop it\nand the schedules"
c: "Collect facts\nwithout secrets"
r: "Platform:\nRed Hat support"
m: "Command line:\nforum or GitHub"
q -> s: "yes"
q -> c: "no"
s -> c
c -> r
c -> m
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** the control node, or an administrator for the platform
- **Changes:** stopping a run can leave servers half changed
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory

## Emergency: a Run Does Damage

1. **Stop it.** On the command line, press `Ctrl+C` once. In the platform, cancel the job
2. **Stop the next one.** Turn off schedules, cron jobs and pipelines
3. **Find out where it got to.** The output shows which servers and tasks are done. A server can be half changed
4. **Don't just run it again.** Decide first: finish it, or [go back](../../operations/procedures/index.md#go-back-after-a-bad-change)
5. Tell the owners of the servers

## Emergency: a Key or a Password Was Stolen

1. Tell the security team **now**
2. Remove the key from all servers, or block the account. Make sure that you have another way in
3. In the platform: delete the tokens, and turn off the credential
4. Change **the secrets themselves**. A new vault password alone doesn't help
5. Keep the logs. Look for runs that nobody knows

## Check for Secrets Before You Share Anything

!!! danger "Logs and support files can have secrets in them"
    Passwords, tokens, keys, customer data, and details about your network can be in the output, in `sos` reports and in screenshots.

    1. Collect only what support asks for. Keep it private, and read **all** of it before you send it
    2. Found a secret? **Don't send the file.** Tell the security team. A search can miss secrets, so a clean result proves nothing
    3. Some files can't be checked. Ask security and the vendor what is in them, before you send them
    4. Send files only through the vendor's **official upload**, to the right case. No email, no chat, no public link
    5. **Never** write a password or a token in a case

    **Did you already share a secret?** Tell the security team right away. Deleting it isn't enough. The secret must be changed.

## What to Collect

| What | How |
|---|---|
| Versions | `ansible --version` and `ansible-galaxy collection list` |
| Settings | `ansible-config dump --only-changed` |
| The error | The whole message of the **first** error, with the file and the line |
| When | Start time with time zone, and what changed since the last good run |
| How many | One server, one group or all? |
| **A small example** | The shortest playbook that shows the problem, with made-up names |

The small example helps most. Often you find the cause while you write it.

### Platform in Containers

From the folder of the installer:

```bash
ansible-playbook -i <inventory_file> ansible.containerized_installer.log_gathering
```

This connects to every server in the file, **installs the tool `sos`**, and makes a report on each one. For the logs of the containers, run this on each server:

```bash
sudo sos report -e aap_containerized -k aap_containerized.username=<install_user>
```

`sos report --clean` hides some names and addresses. **It isn't sure to find all secrets.**

### Platform on OpenShift

```bash
oc adm must-gather \
  --image=registry.redhat.io/ansible-automation-platform-27/aap-must-gather-rhel9 \
  --dest-dir <new_private_folder> -- /usr/bin/ns-gather <namespace>
```

This is for version 2.7. It starts a pod for a short time. See [Red Hat's guide](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.7/troubleshoot-assembly_appendix_troubleshoot_containerized_aap).

## Red Hat Support

You need a subscription for Ansible Automation Platform. Open a case at [access.redhat.com/support](https://access.redhat.com/support).

| Severity | Use it when |
|---|---|
| 1, urgent | Your business is stopped, now |
| 2, high | It works only partly, and your business feels it |
| 3, medium | It works now, but you had a problem or see signs of one |
| 4, low | A question |

These are [Red Hat's definitions](https://access.redhat.com/support/policy/severity), in short. How fast they answer depends on your contract. For severity 1, call as well, and have somebody ready to answer all the time.

## Without a Subscription

| Problem with | Ask |
|---|---|
| How to do something | [The Ansible forum](https://forum.ansible.com/) |
| ansible-core | [github.com/ansible/ansible](https://github.com/ansible/ansible/issues) |
| A collection | The repository of that collection. Its Galaxy page has the link |
| AWX | [The forum](https://forum.ansible.com/). Releases are paused |
| **A security hole** | **Not in public.** Follow [Ansible's page](https://docs.ansible.com/projects/ansible/latest/community/reporting_bugs_and_features.html) |

These places are **public**. Use made-up names and addresses.

## See also

- [Diagnostics](../diagnostics/index.md)
- [Known Issues](../known-issues.md)
