---
tags:
  - troubleshooting
  - cisco-mds
  - san
  - known-issues
description: "Cisco MDS messages and what they mean, plus how to find the known bugs in your exact NX-OS version."
---
# Cisco MDS — Known Issues and Error Codes

<div class="kb-summary">
What common Cisco MDS messages mean, and how to find the known bugs in your NX-OS version.

*Applies to: Cisco MDS 9000 · NX-OS 9.x*
</div>

```d2
direction: down
a: "Note the exact message and version"
q1: "Is it in the tables below?" {shape: diamond}
fix: "Follow the advice"
q2: "Is it in the release notes?" {shape: diamond}
up: "Plan the workaround or upgrade"
tac: "Open a Cisco case"
a -> q1
q1 -> fix: "Yes"
q1 -> q2: "No"
q2 -> up: "Yes"
q2 -> tac: "No"
```

!!! note "What was checked"
    These facts come from published excerpts of Cisco's MDS 9000 guides for NX-OS 9.x. Nothing here was run on a real switch. `10` is an example VSAN and `fc1/4` is an example port, so use your own.

## Before you begin

```bash
show version
show logging last 100
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Copy the **exact** message. Small differences in the wording matter.

## Port Messages

| Message | Meaning | What to do |
|---|---|---|
| `Error disabled - bit error rate too high` | Damaged data is arriving | Check both SFPs, the cable and the patch panel, then turn the port back on |
| `Error disabled - Duplicate SFP serial number` | From 9.3(1), the switch turns off SFPs that share a serial number | Replace them with genuine Cisco SFPs |
| `Suspended due to incompatible speed` | Ports in one port channel have different speeds | Set the same speed on each one |
| `Suspended due to incompatible remote switch WWN` | The port channel's cables go to different switches | Fix the cabling |

## Zoning Messages

These appear in the log after `ZONE-2-ZS_MERGE_FAILED`:

| Reason | Meaning |
|---|---|
| `Default zoning policy conflict` | One switch permits devices that aren't zoned, and the other denies them |
| `Zoning modes does not match` | One switch uses basic mode, and the other uses enhanced |

Agree on the right setting before you change either one. **Changing the default zone from permit to deny cuts off any device that isn't in a zone.** See [An isolated link](common-issues.md#a-link-between-switches-is-isolated).

## Find Known Bugs

1. Find your version with `show version`
2. Read the **release notes** for it, and for newer versions, on [Cisco's MDS page](https://www.cisco.com/c/en/us/support/storage-networking/mds-9000-nx-os-san-os-software/series.html)
3. Search the message in Cisco's [Bug Search Tool](https://bst.cloudapps.cisco.com/bugsearch). You need a Cisco login
4. Check [Cisco's security advisories](https://sec.cloudapps.cisco.com/security/center/publicationListing.x)

Don't upgrade only because a bug **looks** similar. Ask Cisco to confirm it.

## See also

- [Cisco MDS — Common Issues](common-issues.md)
- [Cisco MDS — Escalation](escalation.md)
- [Cisco MDS — Release Notes](../release-notes.md)
