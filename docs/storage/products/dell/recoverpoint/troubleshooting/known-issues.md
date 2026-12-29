---
tags:
  - troubleshooting
  - recoverpoint
  - dell
  - known-issues
description: "Documented RecoverPoint behavior that surprises people, and where to find the known issues for your version."
---
# Dell RecoverPoint — Known Issues and Error Codes

<div class="kb-summary">
Documented behavior that surprises people, and how to find the known issues for your version.

*Applies to: RecoverPoint 5.x. Some facts come from older guides*
</div>

!!! warning "The old table was removed"
    Its error messages, ports and check tool **weren't from any source we could check**. If you wrote a runbook from it, check that runbook.

```d2
direction: right
msg: "Copy the exact message"
ver: "Note every version"
rel: "Read the release notes"
kb: "Search Dell's articles"
sr: "Open a case"
msg -> ver -> rel -> kb
kb -> sr: "No match"
```

## Before you begin

- **Access:** use your own account, with only the rights you need
- **Guide:** have Dell's guide for your **exact** product and version
- **Approval:** get change approval before you change anything
- **Records:** have an approved list of clusters, groups, copies, journals and owners

## Behavior that surprises people

| What happens | Why | What to do |
|---|---|---|
| **An old moment disappears while you're opening it** | Replication carries on, and new data pushes out the oldest moments | To test an **old** moment, follow Dell's advice on pausing first. Or add journal space |
| **The copy falls behind during a test** | New data waits in the journal while the copy is in use | Keep tests short. Finish them properly |
| **Writes to the test copy start failing** | The image access log is full. It's about 20% of the journal by default | Plan the space before a long test |
| **You can't start image access** | SRM is managing the group | Run the test from SRM, or use maintenance mode and **set it back** |
| **Earlier moments vanish after a long pause** | The changes were bigger than the journal | Add journal space before a long pause |
| **Everything is copied again** | The group was disabled, then enabled | **Pause** the transfer instead |
| **The adapter disappears after an SRM upgrade** | Its connection to SRM fails | Remove it in the SRM management page, then add it again (Broadcom) |
| **No events from last month** | The log keeps about 9,000 events (4.1 guide) | Send events to a log server |

## Find issues for your version

1. Get the versions of RecoverPoint, the splitter and the array:

```bash
ssh <cluster-mgmt-ip> -l admin   # or your own CLI user; the prompt is "RPA cluster>"
get_versions
get_splitter_states
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

2. Read **Known issues** and **Fixed issues** in the release notes for your version **and the newer ones**
3. Search Dell's support site for the **exact** message, without your own names or addresses
4. Check the date and version on each article. **Advice for RecoverPoint for VMs may not fit the classic product**
5. If nothing matches, [open a case](escalation.md)

## Verify

- The article lists **your** version and the **same** message
- You know what the fix changes, and how to undo it
- The problem hasn't come back after a busy day

## See also

- [Common Issues](common-issues.md)
- [Diagnostics](diagnostics.md)
- [Broadcom: adapter not found after an SRM upgrade](https://knowledge.broadcom.com/external/article/314067/storage-replication-adapter-sra-not-foun.html)
