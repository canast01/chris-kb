---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "How to collect host details safely and open a Dell support case for APEX storage."
---
# APEX Storage as a Service — Escalation

<div class="kb-summary">
How to collect host details safely and open a Dell support case for APEX storage.

*Applies to: APEX Storage-as-a-Service*
</div>
![APEX Storage as a Service — Escalation](../../../../../assets/storage-dell-apex-storage-as-a-service-troubleshooting-escal.svg)

!!! warning "Check who does each task"
    Dell publishes separate guides for **customer-managed** and **Dell-managed**
    deployments. Use the guide for your deployment, and ask Dell to confirm any task
    that isn't clear: [customer-managed block storage](https://www.dell.com/support/manuals/en-us/apex-data-storage-service/roles_response_cust_mgmd_adss_pub/block-storage-activities?guid=guid-657a6276-bae2-4a82-8f73-4f2f9c2f7051&lang=en-us) or
    [Dell-managed system management](https://www.dell.com/support/manuals/en-in/apex-data-storage-service/roles_responsibilities_adss_colo_onprem_pub/system-management-activities?guid=guid-232c6c9c-5697-4e6a-b0eb-b57fd180829e&lang=en-us).

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- **Access:** use your own account, with only the access you need
- **Agreement:** check your Dell agreement for who does each task, and for response times
- **Changes:** get approval before you change firewalls, hosts or storage

- **Response times:** use the severity levels and response times in your Dell agreement

---

## Before you open a case

- [ ] Note when the problem started and which applications, hosts and volumes it affects
- [ ] Note any recent changes or maintenance
- [ ] Save the host details below **before** you restart or change anything
- [ ] Find your agreement details and the array's serial number or service tag

## Collect details from a Linux host

Save this as `host-storage-diag.sh`. It was tested with fake commands, not on a host
connected to a Dell array. It changes no storage settings.

```bash
#!/bin/bash
# host-storage-diag.sh - collect read-only storage details from a Linux host
# Run it as root. It changes no storage settings. It saves files in a new private folder.
# The files can contain host names, addresses and disk IDs, so review them before sharing.
# Exit codes: 0 = everything was collected, 3 = something is missing (see the list)

set -u
umask 077
out=$(mktemp -d "${HOME:?}/host-storage-diag.XXXXXX") || { echo "UNKNOWN: can't create a private folder"; exit 3; }
missing=0

collect() {
  local name=$1
  shift
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "NOT COLLECTED: $name ($1 is not installed)"
    missing=1
    return
  fi
  "$@" >"$out/$name.txt" 2>&1
  local rc=$?
  if [ "$rc" -ne 0 ]; then
    echo "NOT COLLECTED: $name (exit code $rc, see $name.txt)"
    missing=1
  elif [ ! -s "$out/$name.txt" ]; then
    echo "NOT COLLECTED: $name (no output)"
    missing=1
  fi
}

collect multipath multipath -ll
collect multipath-paths multipathd show paths
collect iscsi-sessions iscsiadm -m session
collect disks lsblk -o NAME,SIZE,TYPE,TRAN,MODEL
collect kernel-log dmesg

# Fibre Channel: record every port, whatever its state
found=0
for port in "${FC_ROOT:-/sys/class/fc_host}"/host*; do
  [ -d "$port" ] || continue
  found=1
  if ! state=$(cat "$port/port_state" 2>/dev/null) || [ -z "$state" ]; then
    echo "NOT COLLECTED: Fibre Channel state for ${port##*/}"
    missing=1
    state=UNKNOWN
  fi
  echo "${port##*/} $state" >>"$out/fc-ports.txt" || missing=1
done
[ "$found" -eq 1 ] || { echo "NOT COLLECTED: no Fibre Channel ports found"; missing=1; }

echo "Files saved in: $out"
if [ "$missing" -ne 0 ]; then
  echo "INCOMPLETE: check each line above (iSCSI or Fibre Channel may not be used here)"
  exit 3
fi
echo "OK: everything was collected. This does not mean the storage is healthy."
```

```text title="Example output (test data)"
Files saved in: /root/host-storage-diag.Ab12Cd
OK: everything was collected. This does not mean the storage is healthy.
```

Exit code 3 means something wasn't collected. That can be normal if the host doesn't
use both iSCSI and Fibre Channel, but check every line.

## Collect details from a Windows host

Only the syntax of this example was checked. **It wasn't run on Windows.**

```powershell
# Run as administrator. Use a new private folder, not a shared one.
$out = Join-Path $env:USERPROFILE ("storage-diag-" + (Get-Date -Format yyyyMMdd-HHmmss))
New-Item -ItemType Directory -Path $out -ErrorAction Stop | Out-Null

# Multipath disks (needs the Multipath I/O feature)
mpclaim -s -d | Out-File "$out\mpclaim.txt"
if ($LASTEXITCODE -ne 0) { Write-Warning "mpclaim failed: the multipath details are missing" }

# Disks
Get-Disk -ErrorAction Stop |
  Select-Object Number, FriendlyName, OperationalStatus, HealthStatus |
  Export-Csv "$out\disks.csv" -NoTypeInformation

# Disk events from the last 4 hours. "No events were found" is different from an access error.
$start = (Get-Date).AddHours(-4)
Get-WinEvent -FilterHashtable @{ LogName = 'System'; ProviderName = 'disk'; StartTime = $start } -ErrorAction Continue |
  Select-Object TimeCreated, Id, LevelDisplayName, Message |
  Export-Csv "$out\disk-events.csv" -NoTypeInformation

# iSCSI sessions (if you use iSCSI)
Get-IscsiSession -ErrorAction Continue |
  Select-Object InitiatorNodeAddress, TargetNodeAddress, IsConnected |
  Export-Csv "$out\iscsi-sessions.csv" -NoTypeInformation

"Files saved in: $out. Check every warning and error above before you rely on them."
```

## Open the case

1. Contact Dell using the support method in your agreement. If production is down, call
   Dell as well, using the number in your agreement.
2. Describe the effect, the start time, recent changes and what you've checked.
3. Remove passwords, keys and private details from the files. Upload them only to the
   location Dell gives you for this case.
4. Ask for the case number, the next step and the time of the next update.
5. If the case isn't moving, follow the escalation steps in your agreement.

## What NOT to do

| Don't | Why | Do this instead |
|---|---|---|
| Remove failed paths or restart hosts first | You could lose evidence or more paths | Collect the details, then ask Dell |
| Update firmware or drivers during the incident | It can hide the cause | Wait until you and Dell agree on a plan |
| Delete data, volumes or snapshots to clear an error | You may not be able to get the data back | Ask Dell for a safe fix |
| Send passwords or keys | Anyone who can read the case could use them | Remove them, and replace any that were shared |

---

## Verify resolution

- Every expected host path is working
- Applications can read and write their data
- Dell explained the cause and any follow-up work, and it's all in the case notes

---

## See also

- [APEX Storage as a Service — Diagnostics](../diagnostics/)
- [APEX Storage as a Service — Common Issues](../common-issues/)
