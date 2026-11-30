---
tags:
  - operations
  - srm
  - vmware
description: "Read-only Site Recovery Manager (SRM) checks that help you find missing VMs, old replicas and certificates that expire soon."
---
# SRM — Health Checks

<div class="kb-summary">
Read-only Site Recovery Manager (SRM) checks that help you find missing VMs, old replicas and certificates that expire soon.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Check both sites" {shape: rectangle}
s2: "Compare with the approved VM list" {shape: rectangle}
s3: "Check replicas, plans and custom steps" {shape: rectangle}
s4: "Check mappings, keys and certificates" {shape: rectangle}
s5: "Record problems without changing anything" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

These checks **don't start a test or recovery**. Product details come from Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf),
and the rest is general safety advice.

!!! danger "No errors doesn't mean healthy"
    An empty list could mean that the check failed or VMs are missing. **Compare the
    results with your approved VM list** at both sites. Never open **Test** or **Run** just
    to check a plan.

## Run This Routine

1. Open Site Recovery and view the site pair from **both sites**. Check that they're
   connected with no new errors.
2. Count the protected VMs and compare them with your approved list. **Investigate any
   missing or extra VM.**
3. Check every protection group and VM. Before an upgrade, the guide says their protection
   status must be **OK**, and each group's recovery status must be **Ready**.
4. Check that every recovery plan is **Ready**, with no cleanup pending. Review its steps
   without starting it.
5. Select the global refresh icon, then review **every custom step**. Steps can be missing
   from the list and **still run**.
6. Check the time of each VM's latest copy against its data loss target (RPO). For arrays,
   ask the storage team to confirm that replication is healthy.
7. Check the network, folder and resource mappings in **both directions**. Check the
   placeholder datastores at **both sites** too.
8. Check that the recovery site has enough compute, memory and storage.
9. For encrypted VMs, check that their [keys are available](../security/encryption.md#encrypted-vms)
   if the protected site is down.
10. Check the dates of the last successful test, cleanup, database backup and configuration
    export. Record every problem, who owns it and when it's due.

**If a check fails, don't restart services, delete placeholders or reconfigure groups to
clear it.** Use [common issues](../troubleshooting/common-issues.md).

## Check When Certificates Expire

This command is read-only. Run it for **each SRM appliance**:

```bash
# Read-only. Run this for each SRM appliance.
host="srm.example.com"   # change this to the appliance's full name
cert=$(openssl s_client -connect "$host:443" -servername "$host" </dev/null 2>/dev/null | openssl x509 2>/dev/null)
if [ -z "$cert" ]; then
  echo "CHECK FAILED: couldn't read a certificate from $host"
else
  printf '%s\n' "$cert" | openssl x509 -noout -enddate
  if printf '%s\n' "$cert" | openssl x509 -noout -checkend 7776000 >/dev/null; then
    echo "OK: more than 90 days left on $host"
  else
    echo "WARNING: expired, or expires within 90 days: $host"
  fi
fi
```

```text title="Expected output"
Example of a healthy result. Your date and server name will be different:
notAfter=<expiry date>
OK: more than 90 days left on srm.example.com
```

| Result | What to do |
|---|---|
| `OK` | Record the date. This **doesn't prove** it's the right certificate or that it's trusted |
| `WARNING` | Plan its replacement now. See the [certificate rules](../security/encryption.md#certificates) |
| `CHECK FAILED` | **The expiry date is unknown.** Check the name, network and appliance |

The default self-signed certificate expires **five years after the appliance first
starts**.

## Check Service Status

In the appliance management page, open **Services** at each site. Don't stop or start
anything. These services should normally start automatically:

| Service | What it does |
|---|---|
| `srm-server` | Main SRM functions |
| `srm-postgress` (spelled this way in the guide) | SRM database |
| `dr-client` and `dr-client-plugin` | Web interface and plug-in |
| `dr-rest` | REST API |
| `rsyslog` | Logs |

A running service **doesn't prove** that the VMs can be recovered.

## Test Recovery Plans

Agree how often to test with the people who own the apps. Get approval for **every** test,
and follow the [safe test steps](procedures.md#safe-recovery-test). **Custom steps can
change production.**

---

## See also

- [VMware SRM — Common Issues](../../troubleshooting/common-issues/)
- [SRM — Procedures](../procedures/)
- [SRM — CLI Reference](../cli-reference/)

## Verify

- You used the steps for your **exact version**
- Every expected VM was checked at **both sites**, and no failed or empty check was treated as healthy
- No test or recovery was started just to check status
