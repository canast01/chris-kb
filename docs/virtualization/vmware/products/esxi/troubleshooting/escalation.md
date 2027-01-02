---
tags:
  - troubleshooting
  - esxi
  - vmware
  - vsphere-8
search:
  boost: 1.5
description: "How to get help from Broadcom for ESXi: what to do after a purple screen, which logs to collect, how to open the case, and what to do when it is slow."
---
# ESXi — Escalation

<div class="kb-summary">
What to leave alone, what to collect, and how to open an ESXi case that gets answered fast.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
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
- **Rights:** root on the host, and its iDRAC or iLO
- **VxRail?** Call Dell first, not Broadcom

!!! danger "Logs can contain secrets"
    Bundles can hold passwords, keys and customer data. Ask your security team what you may send. Use only the upload of the case, never email or chat. Was a password sent by mistake? Tell the security team at once, and change it.

## 1. Don't Make It Worse

| Don't | Do |
|---|---|
| Reset a host with a **purple screen** | Take a picture of **all** the text. Wait for `Disk dump successful`, up to an hour. **Then** restart it ([KB 337182](https://knowledge.broadcom.com/external/article/337182)) |
| Run `services.sh restart` to be quick | First collect logs. With vSAN, LACP or NSX, ask support |
| Update or change drivers now | Wait until the cause is known |
| Use maintenance mode with vSAN problems | Look at [vSAN](../../vsan/troubleshooting/escalation.md) first |

All steps after a crash: [Purple screen](../../../topics/scenarios/psod-esxi-kernel-panic.md).

## 2. Collect

**With vCenter:** right-click the host → **Export System Logs** ([KB 319493](https://knowledge.broadcom.com/external/article/319493)).

**Without vCenter,** on the host ([KB 313542](https://knowledge.broadcom.com/external/article/313542)):

```bash
esxcli system version get
# It takes several minutes. The last lines show where the file is
vm-support -w /vmfs/volumes/<datastore-with-space>
```

After a crash, the bundle also holds the memory dump.

**Storage problem?** Save this while it happens:

```bash
esxcli storage core path list > /vmfs/volumes/<datastore>/paths.txt
```

**Slow?** Record all values for 5 minutes, while it is slow:

```bash
esxtop -b -a -d 5 -n 60 | gzip > /vmfs/volumes/<datastore>/esxtop.csv.gz
```

Also save the hardware log from iDRAC or iLO. For a hardware fault, open a case with the **server maker** too.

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
3. Product: **VMware vSphere ESXi**. Enter the exact build.
4. Title: what is broken, and for how many. Example: *ESXi 8.0 U3: purple screen on 2 of 6 hosts, 40 machines restarted*
5. Choose the severity from the table, and paste your story.
6. Upload the bundles in the case ([KB 140731](https://knowledge.broadcom.com/external/article/140731)). For very large files, use [supportftp.broadcom.com](https://knowledge.broadcom.com/external/article/385549).

| Severity | Meaning | Example | First answer |
|---|---|---|---|
| **1** | Production is down, or data is at risk, and there is no way around it | Several hosts are down, and machines can't start | 30 minutes |
| **2** | An important function is badly broken | One host crashes again and again. HA keeps the machines running | 2 business hours |
| **3** | A small effect | One card shows errors, but the second path works | 4 business hours |
| **4** | A question | Which driver is right? | 8 business hours |

**Severity 1:** also **call**. The numbers are on the [contact page](https://knowledge.broadcom.com/external/article/206567). Say that production is down, and ask for **continuous efforts**. Without that request, or if nobody on your side is available, work stops at the end of the business day ([Broadcom handbook](https://docs.broadcom.com/doc/broadcom-maintenance-policy-handbook)).

Source for the times: [KB 140745](https://knowledge.broadcom.com/external/article/140745). They are for the first answer, not for the repair.

## 4. It Goes Too Slowly

1. Write in the case what the delay costs: how many machines, people or orders.
2. Did it get worse? Raise the **severity** in the case, or call.
3. Use the button **Raise Concern**. A manager contacts you in about 24 hours. The button appears after 12 hours for severity 1, 24 hours for severity 2, and 48 hours for the others ([KB 142527](https://knowledge.broadcom.com/external/article/142527)).

One case for one problem. A second case only splits the information.

## Verify resolution

- [ ] The host is *Connected*, without warnings
- [ ] All storage paths are active
- [ ] One test machine runs on the host for a day, before the others come back
- [ ] The cause is written down, and who prevents it next time

## See also

- [ESXi — Diagnostics](diagnostics.md)
- [ESXi — Common Issues](common-issues.md)
- [Evidence Collection](../../../operations/runbooks/evidence-collection.md)
