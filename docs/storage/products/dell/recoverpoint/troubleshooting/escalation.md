---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "When to call Dell Support about RecoverPoint, what to collect, and what not to do while you wait."
---
# RecoverPoint — Escalation

<div class="kb-summary">
When to call Dell Support, what to collect, and what not to do while you wait.

*Applies to: RecoverPoint 5.x. Some facts come from older guides*
</div>

```d2
direction: down
q: "Is recovery needed now?" {shape: diamond}
call: "Phone Dell and the incident lead"
save: "Save the state at both sites"
sec: "Check the files for secrets"
case: "Open the case"
q -> call: "Yes"
call -> save
q -> save: "No"
save -> sec -> case
```

## Before you begin

- **Access:** use your own account, with only the rights you need
- **Guide:** have Dell's guide for your **exact** product and version
- **Approval:** get change approval before you change anything
- **Records:** have an approved list of clusters, groups, copies, journals and owners

## When to call

**Phone Dell straight away if:**

- production is down and the copy won't open
- you need to fail over, but the group has an error
- more than one RPA is down in a cluster
- the earlier moments have gone, and you need one of them
- something wrote to a copy, or you suspect an attack. **Call your security team too**

**Open a case online if** the copy is behind but still moving, one RPA is down, or a splitter shows an error and production is fine.

Find the phone number, severity levels and reply times in **your own support contract**. The ones on old versions of this page couldn't be confirmed.

## While you wait

| Don't | Because |
|---|---|
| Fail over from a group with an error | The copy may be old or incomplete |
| Disable a group | It **deletes the journal** |
| Delete, shrink or format a journal | You lose the earlier moments |
| Remove a splitter | It can force a full copy |
| Restart several RPAs | Replication may stop, and evidence is lost |
| Upgrade | It adds a second problem |
| Finish a test copy that you still need | It can discard its changes |

If Dell asks for one of these, **ask what will be lost**, and get your incident lead's approval.

## Collect

**1. The state at both sites:**

```bash
ssh <cluster-mgmt-ip> -l admin   # or your own CLI user; the prompt is "RPA cluster>"
get_versions
get_system_status
get_rpa_states
get_splitter_states
get_groups
get_group_state group=<group>
get_events_log
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

**2. The logs:** in Unisphere for RecoverPoint, select **Admin > System Analysis Tools > Collect System Information**. Include both sites and the splitters. You may need `boxmgmt` rights to download the file.

**3. What happened:**

```text
Product and version, both sites:
Array, splitter and their versions:
What is broken:
Groups affected (how many, how important):
Is production working?
Last good moment on the copy:
Started (time and time zone):
Changes in the last 24 hours:
What we have tried:
What we need (for example: fail over by 14:00):
Contact, and who can approve a failover:
```

!!! danger "Check for secrets before you share anything"
    Logs and command output can contain passwords, keys, customer data and details about your systems. Check **all** of it, get approval, and use only Dell's official upload. If you find a secret, **don't send the file. Contact the security team.**

## Open the case

1. Sign in to Dell's support site. Use your RecoverPoint serial number or service tag
2. Choose the severity that fits the **real effect on the business**
3. Paste the "what happened" text, and upload the files with Dell's own upload
4. If it's urgent, **phone as well**, and give the case number
5. Write down every instruction, who gave it and when

## If nobody replies

Phone and ask for the **duty manager**. Say what the business loses each hour. Tell your Dell account manager too.

## Verify

- Every group is replicating, and the delay is normal
- You know **why** it happened
- A new bookmark can be opened in a test
- The case says what was done. Your runbook is up to date
- Private copies of the logs have been deleted

## See also

- [Diagnostics](diagnostics.md)
- [Common Issues](common-issues.md)
- [Procedures](../operations/procedures.md)
