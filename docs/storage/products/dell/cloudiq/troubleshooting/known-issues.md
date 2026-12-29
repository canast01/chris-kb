---
tags:
  - troubleshooting
  - cloudiq
  - dell
  - known-issues
description: "CloudIQ (Dell AIOps) behavior that looks like a bug but usually is not, and where to check for real outages and known issues."
---
# Dell CloudIQ — Known Issues and Error Codes

<div class="kb-summary">
CloudIQ behavior that looks like a bug but usually isn't, and where to check for real outages.

*Applies to: CloudIQ (Dell AIOps)*
</div>

```d2
direction: down
q1: "Does the web page open?" {shape: diamond}
st: "Check Dell's status page and your network"
q2: "Is one system wrong, or all of them?" {shape: diamond}
one: "Check that system directly"
all: "Check the gateway"
new: "New system? Allow up to 24 hours"
q1 -> st: "No"
q1 -> q2: "Yes"
q2 -> one: "One"
q2 -> all: "All"
one -> new
```

## Before you begin

- **CloudIQ is run by Dell.** There's no version for you to update, so a real bug is Dell's to fix
- **This isn't a list of Dell's bugs.** Check Dell's status page and support articles for those
- **No data isn't good news.** Check the storage system directly

## Systems

| What you see | Usual cause | What to do |
|---|---|---|
| A system shows as offline, but it works | Its data isn't reaching Dell | Follow [Diagnostics](diagnostics.md) |
| Data is old for every system behind one gateway | The gateway, or its way out to Dell | See [Gateway operations](../../secure-connect-gateway/operations/index.md#a-system-stopped-reporting) |
| A new system has no charts yet | The first data can take up to 24 hours | Wait, then check that cloud monitoring is on |
| An alert is still there after the fix | Alerts are cleared on the storage system | Clear it there |

## Web Page and Emails

| What you see | Usual cause | What to do |
|---|---|---|
| You can't sign in | Your account, your browser or a Dell outage | Try a private window, then Dell's status page |
| You can sign in, but systems are missing | Your account or your filters don't include them | Clear the filters, then ask your CloudIQ admin |
| Emails don't arrive | Your own settings, a daily limit or a spam filter | Check **Admin > Settings > Notifications** |

## Verify

- The system's Last Contact Time is recent
- A test alert from the storage system arrived

## See also

- [Common Issues](common-issues.md)
- [Diagnostics](diagnostics.md)
- [Escalation](escalation.md)
