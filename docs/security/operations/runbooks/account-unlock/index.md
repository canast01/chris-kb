---
tags:
  - operations
  - security
description: "| Field | Value | |---|---| | Risk | Low | | Approval | Verify requester identity — no change ticket required for standard user accounts | | Estimated..."
---
# Account Unlock Runbook

<div class="kb-summary">
| Field | Value | |---|---| | Risk | Low | | Approval | Verify requester identity — no change ticket required for standard user accounts | | Estimated time | 5–15 minutes | | Impact | User regains access; no service disruption |
</div>

| Field | Value |
|---|---|
| Risk | Low |
| Approval | Verify requester identity — no change ticket required for standard user accounts |
| Estimated time | 5–15 minutes |
| Impact | User regains access; no service disruption |

```d2
direction: down

process_flow: "Process Flow" {shape: rectangle}
step_3_fix_root_cause: "Step 3 — Fix Root Cause" {shape: rectangle}
step_4_unlock_the_account: "Step 4 — Unlock the Account" {shape: rectangle}
step_5_validate_authentication: "Step 5 — Validate Authentication" {shape: rectangle}
linux_sssd_if_applicable: "Linux / SSSD (if applicable)" {shape: rectangle}
checklist: "Checklist" {shape: rectangle}

process_flow -> step_3_fix_root_cause: uses
step_3_fix_root_cause -> step_4_unlock_the_account: uses
step_4_unlock_the_account -> step_5_validate_authentication: uses
step_5_validate_authentication -> linux_sssd_if_applicable: uses
linux_sssd_if_applicable -> checklist: uses
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Process Flow

Key fields in Event ID 4740:

| Field | Meaning |
|---|---|
| Caller Computer Name | Machine generating bad password attempts |
| Account Name | Locked account |
| Failure Reason | Usually "bad password" |

## Step 3 — Fix Root Cause

| Cause | Where to look | Fix |
|---|---|---|
| Stale cached credentials | Mobile device, Remote Desktop saved creds | Clear saved credentials on device |
| Scheduled task | Task Scheduler on caller machine | Update task credentials |
| Service with old password | Services console / `sc qc <svc>` | Update service account password |
| Mapped drive | `net use` output | Remove and re-add drive mapping |
| Repeated MFA failure | Azure AD Sign-In logs | Investigate for unauthorised attempts |

## Step 4 — Unlock the Account

```powershell
# Unlock single account
Unlock-ADAccount -Identity <username>

# Confirm unlocked
Get-ADUser -Identity <username> -Properties LockedOut | Select-Object Name, LockedOut
```

**Reset password and unlock (if password is also compromised):**
```powershell
Set-ADAccountPassword -Identity <username> -Reset `
    -NewPassword (ConvertTo-SecureString "<NewPass>" -AsPlainText -Force)
Unlock-ADAccount -Identity <username>
```

## Step 5 — Validate Authentication

```powershell
Get-ADUser -Identity <username> -Properties LockedOut, BadLogonCount |
    Select-Object Name, LockedOut, BadLogonCount
# LockedOut should be False; BadLogonCount should be 0
```

## Linux / SSSD (if applicable)

```bash
# Check lock state (RHEL 7 / pam_tally2)
pam_tally2 --user <username>
pam_tally2 --user <username> --reset

# RHEL 8+ (faillock)
faillock --user <username>
faillock --user <username> --reset
```


```text title="Expected output"
Login Failures before reset:
<username>              : 5

Login Failures after reset:
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `pam_tally2: User not known` | Verify the username exists with `id <username>` before running the command. |
    | `faillock: user '<username>' does not exist in /var/log/faillog` | The user has no failed login attempts recorded; check spelling or confirm the user has attempted login. |
## Checklist

- [ ] Requester identity confirmed
- [ ] Account ownership verified (not an unattended service account)
- [ ] Lockout source identified and documented
- [ ] Root cause fixed or noted if deferred
- [ ] Account unlocked
- [ ] User confirmed able to authenticate
- [ ] Ticket updated with lockout source and fix applied

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [Certificate Renewal](../certificate-renewal/)
- [Chris Kb — Overview](../)
