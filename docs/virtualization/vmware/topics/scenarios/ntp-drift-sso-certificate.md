---
tags:
  - scenarios
  - vmware
description: "Wrong time on vCenter or ESXi hosts looks like a login or certificate problem: how to check it and how to correct it."
---
# NTP Drift Causing SSO or Certificate Errors

<div class="kb-summary">
Logins fail or certificates look invalid, but the real cause is a wrong clock. Check and correct the time.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

**Check the time first. It takes one minute.** A wrong clock makes good passwords and good certificates look bad.

```d2
direction: down

src: "Your time servers\nat least three"
vc: "vCenter"
esx: "ESXi hosts"
ad: "Active Directory"
sso: "Login fails"
vsan: "vSAN time alarm\nabove 60 seconds"

src -> vc
src -> esx
src -> ad
vc -> sso: "if the clock is wrong"
ad -> sso: "if the clock is wrong"
esx -> vsan: "if it differs from vCenter"
```

## What does it look like?

| You see | Why |
|---|---|
| Right password, but login fails | A login token is only valid for a short time |
| Certificate *expired* or *not yet valid* | The clock is compared with the dates in the certificate |
| Only domain users can't log in | Kerberos needs the same time on vCenter and the domain controllers |
| *Time is synchronized across hosts and VC* in Skyline Health | More than 60 seconds between vCenter and a host ([KB 326424](https://knowledge.broadcom.com/external/article/326424)) |
| vCenter's main service doesn't start | Named as a possible result in the [vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf) |

## Step 1: Compare the clocks

Run this at the same moment on vCenter, on each host and on a domain controller or time server:

```bash
date -u
```

All must show the same time. Time zones don't matter, because `-u` shows UTC.

## Step 2: Is NTP working?

This works on vCenter (type `shell` first) and on ESXi:

```bash
ntpq -pn
```

| Column | Good | Bad |
|---|---|---|
| First character | `*` marks the server in use | No `*` at all |
| `refid` | An address or name | `.INIT.` means no answer |
| `reach` | `377` means that the last eight checks worked | `0` |
| `offset` | A small number. The unit is **milliseconds** | Thousands |

vCenter 8 uses `ntpd`, so `chronyc` isn't the right tool here ([KB 429860](https://knowledge.broadcom.com/external/article/429860), [KB 389172](https://knowledge.broadcom.com/external/article/389172)).

## Step 3: Find the cause

- [ ] UDP port 123 is open to the time servers
- [ ] The names of the time servers resolve
- [ ] The time servers themselves are right
- [ ] ESXi firewall: the `ntpClient` rule allows your servers ([KB 443386](https://knowledge.broadcom.com/external/article/443386))
- [ ] vCenter and hosts use the **same** servers

More for ESXi: [KB 312204](https://knowledge.broadcom.com/external/article/312204).

## Step 4: Correct it

=== "ESXi host"

    1. Select the host, then **Configure → System → Time Configuration**.
    2. Add or edit **Network Time Protocol**. Broadcom advises at least three servers.
    3. Select **Test Services**.

=== "vCenter"

    1. Open `https://<vcenter-fqdn>:5480` and log in as `root`.
    2. Go to **Time → Edit**, choose **NTP**, and enter the servers with commas between them.
    3. Save ([KB 313945](https://knowledge.broadcom.com/external/article/313945)).

    Without the web page, in the appliance shell:

    ```text
    ntp.test --servers <server1>,<server2>,<server3>
    ntp.set --servers <server1>,<server2>,<server3>
    timesync.set --mode NTP
    ntp.get
    ```

    `ntp.set` **replaces** the old list.

!!! warning "A big jump is a change"
    If a clock is wrong by hours, tell the owners first. Logs, scheduled jobs, backups and domain logins on it are affected.

## Step 5: If login still fails

1. Wait a few minutes, and use a new browser window.
2. Restart the vCenter services in a quiet moment: [how](../../operations/runbooks/vcenter-outage.md#step-3-are-the-services-running).
3. Still not working? Then it wasn't only the time. Check the [certificates](certificate-expiry-rotation.md).

!!! danger "Don't raise the clock tolerance"
    Single Sign-On has a *Clock Tolerance* setting. Raising it only hides the problem.

## Verify

- [ ] `date -u` is the same everywhere
- [ ] `ntpq -pn` shows a `*` line on vCenter and on every host
- [ ] The vSAN time check is green
- [ ] Local and domain users can log in
- [ ] A monitor checks the time from now on

## See also

- [Time and DNS validation](../time-dns-validation/index.md)
- [vCenter down](vcenter-down.md)
- [Scenarios](index.md)
