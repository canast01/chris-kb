---
tags:
  - troubleshooting
  - vcenter
  - vmware
  - vsphere-8
search:
  boost: 1.5
description: "How to get help from Broadcom for vCenter: what not to touch, which logs to collect, how to open the case, and what to do when it is slow."
---
# vCenter — Escalation

<div class="kb-summary">
What to leave alone, what to collect, and how to open a vCenter case that gets answered fast.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
s: "1. Stop changing things"
c: "2. Collect logs,\nbefore any restart"
o: "3. Open the case"
p: "Production down?\nAlso call"
r: "Too slow?\nRaise Concern"
s -> c -> o -> p -> r
```

## Before you begin

- **A login** at support.broadcom.com that is linked to your **Site ID**. A new login can take up to 48 hours, so make it before you need it ([KB 142884](https://knowledge.broadcom.com/external/article/142884))
- **Rights:** root on the appliance, and `administrator@vsphere.local`
- **VxRail?** Call Dell first, not Broadcom

!!! danger "Logs can contain secrets"
    Bundles can hold passwords, keys and customer data. Ask your security team what you may send. Use only the upload of the case, never email or chat. Was a password sent by mistake? Tell the security team at once, and change it.

## 1. Don't Make It Worse

**Stay calm: your machines go on running without vCenter.** HA also works. You only can't manage them.

| Don't | Do |
|---|---|
| Change the database by hand | Only with support |
| Delete files to get space | [Follow the steps](common-issues.md) for a full disk |
| Remove hosts and add them again | You lose folders, rights and statistics. Ask first |
| Go back to a snapshot with linked vCenters | All of them must go back together, or none |
| Start a failed upgrade again and again | Keep the old appliance, and collect its logs |

## 2. Collect

```bash
# On the appliance, in the shell
df -h
service-control --status --all
# The bundle is saved in /storage/log. Move it away afterwards
vc-support -l
```

**No space left?** Use the browser instead: `https://<vcenter>:5480` → **Actions → Create Support Bundle**. Source: [KB 330178](https://knowledge.broadcom.com/external/article/330178).

| Problem | Also look at |
|---|---|
| Nobody can sign in | `/var/log/vmware/sso/` |
| vCenter stops, or hosts disconnect | `/var/log/vmware/vpxd/vpxd.log` |
| An update failed | `/var/log/vmware/applmgmt/` |

They are all in the bundle. Write the exact error text in the case.

**Write down the story.** This saves the most time:

```text
Product and build:
Problem, in one sentence:
Started at (with time zone):
Last time it worked:
What changed in the 24 hours before:
What we tried, and what happened:
How many machines and people are affected:
```

## 3. Open the Case

1. Sign in at [support.broadcom.com](https://support.broadcom.com/), and open **My Cases**.
2. Describe the problem, with the product name. Then choose **Create Case**. Is production down? Choose **Log a Production Down Issue**.
3. Product: **VMware vCenter Server**. Enter the exact build.
4. Title: what is broken, and for how many. Example: *vCenter 8.0 U3: vpxd does not start after the update, 60 hosts not managed*
5. Choose the severity from the table, and paste your story.
6. Upload the bundles in the case ([KB 140731](https://knowledge.broadcom.com/external/article/140731)). For very large files, use [supportftp.broadcom.com](https://knowledge.broadcom.com/external/article/385549).

| Severity | Meaning | Example | First answer |
|---|---|---|---|
| **1** | Production is down, or data is at risk, and there is no way around it | vCenter is down, and an important recovery or change can't wait | 30 minutes |
| **2** | An important function is badly broken | vCenter stops every day | 2 business hours |
| **3** | A small effect | The charts are empty | 4 business hours |
| **4** | A question | How do we plan the upgrade? | 8 business hours |

**Severity 1:** also **call**. The numbers are on the [contact page](https://knowledge.broadcom.com/external/article/206567). Say that production is down, and ask for **continuous efforts**. Without that request, or if nobody on your side is available, work stops at the end of the business day ([Broadcom handbook](https://docs.broadcom.com/doc/broadcom-maintenance-policy-handbook)).

Source for the times: [KB 140745](https://knowledge.broadcom.com/external/article/140745). They are for the first answer, not for the repair.

## 4. It Goes Too Slowly

1. Write in the case what the delay costs: how many machines, people or orders.
2. Did it get worse? Raise the **severity** in the case, or call.
3. Use the button **Raise Concern**. A manager contacts you in about 24 hours. The button appears after 12 hours for severity 1, 24 hours for severity 2, and 48 hours for the others ([KB 142527](https://knowledge.broadcom.com/external/article/142527)).

One case for one problem. A second case only splits the information.

## Verify resolution

- [ ] You can sign in, and all hosts are *Connected*
- [ ] `df -h` shows space on every line
- [ ] The step that failed works again
- [ ] A new backup is complete
- [ ] The cause is written down, and who prevents it next time

## See also

- [vCenter — Diagnostics](diagnostics.md)
- [vCenter — Common Issues](common-issues.md)
- [vCenter Outage Runbook](../../../operations/runbooks/vcenter-outage.md)
