---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Escalating Unity XT problems to Dell Support: first checks, safe data collection with read-only CLI commands, the case description, and what not to do."
---
# Unity XT — Escalation

<div class="kb-summary">
How to escalate a Unity XT problem to Dell Support: what to check first, what to collect safely with read-only commands from Dell's Unisphere CLI guide, how to describe the problem, and what not to do during an incident.

*Applies to: Unity XT 380F / 480F / 680F / 880F running OE 5.x*
</div>

![Unity XT — Escalation](../../../../../assets/storage-dell-unity-troubleshooting-escalation.svg)

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

Commands come from Dell's **Unity Unisphere CLI User Guide** (version 5.5.5, Rev. A19, September 2026). The rest is
general advice: Dell's own support pages and your support contract define how cases, severities and response times
work. Nothing here was run on a real array.

- **Access:** the **Operator** role (view only) is enough for the checks. Service information needs **service user
  credentials**, according to Dell's guide
- **Connection:** replace `<switches>` with your approved connection options, **including `-d <array>`**. See
  [CLI Reference](../operations/cli-reference.md#connect-safely). Never type a password in the command
- **Check for an existing case:** if remote support (Dell Technologies Connectivity Services) is set up, Dell may
  already have received the alert. Check your open cases before you open a new one

!!! danger "Keep at least one storage processor running"
    **Don't restart an SP while the other one is down or not `Mode = Normal`.** Hosts could lose all access. Don't
    change pools, add drives or start an upgrade during an incident. Wait for Dell Support.

## Pre-Escalation Self-Check

These only show information:

| Check | Command (after `uemcli <switches>`) | What to record |
|---|---|---|
| Model, serial number, health | `/sys/general show -detail` | Model, Product serial number, Health state and details |
| OE version | `/sys/soft/ver show` | Installed version |
| Storage processors | `/env/sp show -detail` | Mode and Health state of spa and spb |
| Active alerts | `/event/alert/hist show -severity warning` | IDs, times, severities and messages |
| Pools | `/stor/config/pool show -detail` | Health state, Remaining space |
| Drives | `/env/disk show` | Any drive not OK (5) |
| Replication | `/prot/rep/session show` | Health state, Sync State |
| Remote support | `/sys/support/connectivityservices show` | Whether Dell receives alerts |

A blank or failed result isn't a pass: check in Unisphere too.

## Step-by-Step Data Collection

1. **Run the self-check above** and save the output in a private place. Check it for secrets before you share it.
2. **Collect service information only when Dell Support asks**, using service user credentials:

    ```bash
    uemcli <switches> /service/system collect -serviceInfo
    uemcli <switches> -download -d <folder> serviceInfo
    ```

    After `-download`, `-d` is the **folder on your computer**. Unisphere can also collect it. Send it only through
    the secure upload in your Dell case.

3. **Write the timeline:**

    ```text
    Unity model and serial number:
    OE version:
    Issue first seen (time and time zone):
    Last known healthy:
    Changes in the 24 hours before:
    What hosts and applications see:
    Health state of SPs, pools and drives:
    Active alerts (IDs and messages):
    Steps already taken (and steps deliberately NOT taken):
    Existing Dell case number, if any:
    ```

## How to Open the Case

Open the case through Dell Support for your array's serial number, following Dell's current support site and your
contract. Choose the severity from **business impact**: for example, production I/O stopped is more severe than one
SP down with I/O continuing. Put the symptom and scope in the summary, paste the timeline, and attach only what Dell
asks for. For production-down problems, also phone Dell Support, using the number on Dell's support site or in your
contract.

## What NOT to Do

| Don't | Why | Instead |
|---|---|---|
| Restart the only working SP | Hosts could lose all access | Keep it running; let Dell assess the faulted SP |
| Change pools, add drives or expand during an incident | It can make recovery harder | Freeze changes until Dell confirms it's safe |
| Pull a drive without Dell's confirmation | The wrong drive could cause data loss | Let Dell identify the drive |
| Start an OE upgrade during an incident | Dell's guide says the upgrade fails if a component is degraded, and it adds risk | Wait until Dell confirms the system is healthy |
| Delete snapshots, LUNs or file systems to free space | Data loss | Plan more space with the storage team |
| Open a second case for the same incident | It splits the history | Update the existing case |

## Useful Commands for Case Updates

```text
uemcli <switches> /sys/general show -detail
uemcli <switches> /env/sp show -detail
uemcli <switches> /event/alert/hist show -fromTime "<YYYY-MM-DD HH:MM:SS>"
uemcli <switches> /stor/config/pool show -detail
```

## Support Response Times

Response times depend on your Dell support contract and the case severity. Check your contract or ask your Dell
account team. This page doesn't list them, because they change.

## Verify Resolution

- `/env/sp show` shows both SPs `Mode = Normal` and OK (5)
- `/sys/general show -detail` shows OK (5), and Unisphere loads and shows OK
- No unexplained active alerts in `/event/alert/hist show`
- Pools and drives are OK (5)
- Hosts have all their paths back (check multipathing on each affected host)
- The application owners confirm their systems are working

---

## See also

- [Unity — Diagnostics](../diagnostics/)
- [Unity — Common Issues](../common-issues/)

---
