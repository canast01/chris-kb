---
tags:
  - netapp
  - operations
description: "A read-only PowerShell check for failed, unfinished or missing SnapCenter jobs."
---
# SnapCenter — Scripts

<div class="kb-summary">
A read-only PowerShell check for failed, unfinished or missing SnapCenter jobs.

*Applies to: NetApp SnapCenter 6.2*
</div>
![SnapCenter — Scripts](../../../../../assets/storage-netapp-snapcenter-operations-scripts.svg)

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

---

## Daily job check (PowerShell)

This script checks SnapCenter's job report for **one day**. It doesn't change anything. It
passed 24 tests using fake SnapCenter commands in PowerShell 7.7, but **wasn't run with a
real SnapCenter server**.

- **Check a finished day:** it checks yesterday by default, using the date on your computer.
  SnapCenter uses the **server's** time zone, so set `-Date` if yours is different.
- **Set the lowest number of completed backup jobs you expect:** use `-MinBackupJobs`. If
  there are fewer, the script reports a problem even if none failed. Some jobs back up
  several resources, so this isn't a count of resources.
- **Use the right account:** people without an administrator role may see only their own
  jobs. Check that the account can see every job.
- **Unknown results:** errors, unfinished jobs and other statuses return 3, not OK.
- **What it can't tell you:** it doesn't check every resource, copies on secondary storage
  or whether a restore will work.

```powershell
# snapcenter_jobs.ps1 - read-only check of one day's SnapCenter jobs
# First run Open-SmConnection in this window. Use an account that can see every job.
# Usage: ./snapcenter_jobs.ps1 -Date 2026-11-28 -MinBackupJobs 20
# Exit codes: 0 = OK, 2 = problem found, 3 = UNKNOWN (don't treat it as healthy)
param(
    [datetime]$Date = (Get-Date).Date.AddDays(-1),
    [int]$MinBackupJobs = 0
)

if ($MinBackupJobs -lt 1) {
    Write-Output 'UNKNOWN: set -MinBackupJobs to the fewest backup jobs you expect that day'
    exit 3
}
try {
    $jobs = @(Get-SmJobSummaryReport -Date $Date -ErrorAction Stop)
}
catch {
    Write-Output "UNKNOWN: the job report failed: $($_.Exception.Message)"
    exit 3
}

$problem = $false
$unknown = $false
$ids = @{}
$completedBackups = 0
foreach ($job in $jobs) {
    $id = "$($job.SmJobId)"
    $status = "$($job.Status)"
    if (-not $id -or -not $status -or $ids.ContainsKey($id)) {
        Write-Output 'UNKNOWN: a job has a missing or repeated ID, or no status'
        $unknown = $true
        continue
    }
    $ids[$id] = $true
    if ($status -eq 'Completed') {
        if ("$($job.JobType)" -eq 'Backup') { $completedBackups++ }
    }
    elseif ($status -eq 'Failed') {
        Write-Output "PROBLEM: job $id failed: $($job.JobName) $($job.JobError)"
        $problem = $true
    }
    else {
        Write-Output "UNKNOWN: job $id has the status '$status': $($job.JobName)"
        $unknown = $true
    }
}
if ($completedBackups -lt $MinBackupJobs) {
    Write-Output "PROBLEM: $completedBackups backup jobs completed, expected at least $MinBackupJobs"
    $problem = $true
}

if ($problem) { exit 2 }
if ($unknown) { exit 3 }
Write-Output "OK: all $($jobs.Count) jobs completed, including $completedBackups backup jobs"
exit 0
```

### Run the script

Use a window that has NetApp's SnapCenter commands:

```powershell
# Enter your sign-in details when asked. Don't type a password in the command.
Open-SmConnection -SMSbaseUrl https://snapcenter.example.com:8146
./snapcenter_jobs.ps1 -Date 2026-11-28 -MinBackupJobs 20
"Exit code: $LASTEXITCODE"
```

```text title="Example output (test data)"
OK: all 22 jobs completed, including 20 backup jobs
Exit code: 0
```

| Exit code | Meaning | What to do |
|---|---|---|
| 0 | Enough backup jobs completed, and no other jobs failed or had an unknown status | Check your most important resources separately |
| 2 | A job failed, or too few backup jobs completed | Check each `PROBLEM` and `UNKNOWN` line |
| 3 | UNKNOWN: the report failed, or a result isn't clear | Check by hand. **Don't treat it as healthy** |

Source: [`Get-SmJobSummaryReport`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Get-SmJobSummaryReport.html)

## Don't use the old scripts

They used commands that aren't in NetApp's reference, and could miss backups that never
ran. One turned off certificate checks, and some kept passwords in environment variables.

---

## Verify

- Test the alerts: set `-MinBackupJobs` too high, then run the script without signing in
- Make sure your monitoring treats exit code 3 as a problem

---

## See also

- [Snapcenter — Procedures](../procedures/)
- [Snapcenter — CLI Reference](../cli-reference/)
- [Snapcenter — Health Checks](../health-checks/)
