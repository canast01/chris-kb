---
tags:
  - srm
  - troubleshooting
  - vmware
search:
  boost: 1.5
description: "How to collect Site Recovery Manager (SRM) evidence from both sites without making a failed recovery worse."
---
# SRM — Diagnostics

<div class="kb-summary">
How to collect Site Recovery Manager (SRM) evidence from both sites without making a failed recovery worse.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Record the failure" {shape: rectangle}
s2: "Collect logs from both sites" {shape: rectangle}
s3: "Check replication" {shape: rectangle}
s4: "Check the site pair" {shape: rectangle}
s5: "Ask for help before a live change" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

!!! danger "Collect evidence before you change anything"
    Don't rerun, cancel, clean up or reprotect a failed recovery until you know which VM
    copies are running at **both sites**. For a real recovery, contact your incident lead
    and follow the [escalation steps](escalation.md) first.

These steps come from Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf), unless another guide is linked. They're for the
**Linux appliance**, so don't use Windows paths or services from old pages.

## Step 1: Record What Happened

1. Write down the plan, whether it was a test or a real recovery, the failed step, the
   exact error and the time.
2. Check recent tasks at **both sites**. The guide says to check the logs at both, too.
3. Record the SRM, vCenter and replication versions. For arrays, also record the array
   and storage adapter (SRA) versions.

## Step 2: Collect Logs from Both Sites

1. In the vSphere Client, select **Site Recovery** > **Open Site Recovery**.
2. Select the site pair, then **View Details**.
3. On the **Site Pair** tab, select **Summary**. In the Live Site Recovery box, select
   **Actions**.
4. Select a server and **Export Logs**, then **Download**. Do this for **each site**.

The server bundle includes system information and reports for the latest recovery plans.
**Store it securely.** Check it for sensitive details, and only share it with Support.

### If You Can't Use the vSphere Client

On the SRM appliance, go to `/opt/vmware/dr/bin/` and run the command for your account:

| Account | Command |
|---|---|
| `admin` | `sudo ./dr-support-linux.sh` |
| `root` | `./dr-support-linux.sh` |

The guide gives two places for the bundle, so check both:
`/opt/vmware/support/logs/Support` and `/var/log/vmware/Support/`. Check its time and size
before you copy it.

## Step 3: Find the Right Log

| What you need | Where to look |
|---|---|
| Main SRM server log | `/var/log/vmware/srm/`, in the latest `vmware-dr` log |
| SRM web interface | `/var/log/vmware/dr-client/`, in `dr.log` |
| Appliance management page | `/var/log/vmware/drconfigui/`, in `drconfigui.log` |
| SRA logs | In the collected log bundle |
| vCenter and ESXi | Their logs may help too. Check both sites |

Use the time of the failure to find the right entries. Finding no errors **doesn't prove**
that SRM is healthy. The main log also has **no security messages** about sign-ins or
connections to the other site.

Don't change log levels during a recovery. Ask Broadcom Support first, because the most
detailed level noticeably slows SRM down.

## Step 4: Check Replication

- **vSphere Replication:** collect its
  [support bundle](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/troubleshooting-vsphere-replication/generate-vsphere-replication-support-bundle.html). Check its status and the latest replica time.
- **Array-based replication:** ask the storage team to collect the array and SRA logs
  using the vendor's guide. Don't restart services, change replication or make a replica
  writable.

## Step 5: Check the Site Pair

1. Check the connection from **both sites**.
2. Check DNS, the time, vCenter and the [ports](../architecture/ports.md).
3. Check the [certificates](../security/encryption.md#certificates).

!!! danger "Don't accept a certificate you haven't checked"
    Confirm its thumbprint with the system's owner **in another way**, such as a phone
    call. If it changed unexpectedly, stop and contact your security team.

---

## See also

- [SRM — Common Issues](../common-issues/)
- [SRM — Escalation](../escalation/)

## Verify resolution

- The incident lead has confirmed which VM copies are in use, and the old ones can't be used by mistake
- Both sites show the site pair connected, with no new errors
- Replication is healthy, and the latest replica time is acceptable
- App owners have checked their apps and data
- Protection is working in the right direction
- If a test is approved, it follows the [safe test steps](../operations/procedures.md#safe-recovery-test). Don't start a test or recovery just to prove that a fix worked
