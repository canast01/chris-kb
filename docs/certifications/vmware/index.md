---
tags:
  - certifications
  - vmware
description: "VMware certifications: the five VCP exams for version 9, what happened to VCP-DCV, and pages for planning, notes and weak areas."
---
# VMware Certification

<div class="kb-summary">
Pick a VMware exam for version 9, plan it, and practise the parts that people get wrong.

*Applies to: VMware certifications for VCF and vSphere Foundation 9.0, checked on 2026-12-31*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="exam-tracking/">
  <strong>Exam Tracking</strong>
  <span>The five exams, rules and your own results.</span>
</a>

<a class="kb-card" href="review-plan/">
  <strong>Review Plan</strong>
  <span>Ten weeks to VCF Administrator.</span>
</a>

<a class="kb-card" href="practice-notes/">
  <strong>Practice Notes</strong>
  <span>From question to answer, and new names.</span>
</a>

<a class="kb-card" href="products/">
  <strong>Products</strong>
  <span>What each part of VCF does.</span>
</a>

<a class="kb-card" href="weak-areas/">
  <strong>Weak Areas</strong>
  <span>Pairs that are easy to mix up.</span>
</a>

<a class="kb-card" href="vcp-dcv/">
  <strong>vSphere 8 Topics</strong>
  <span>Topics of the old exam VCP-DCV, with our pages.</span>
</a>

</div>

## Where to start

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "What do you have?"
v: "vSphere Foundation"
c: "Cloud Foundation (VCF)"
a: "Run it:\nAdministrator"
s: "Fix it:\nSupport"
d: "Plan it:\nArchitect"
q -> v
q -> c
v -> a
v -> s
c -> a
c -> s
c -> d
```

## What happened to VCP-DCV

The vSphere 8 exam **2V0-21.23** seems to have ended. People in Broadcom's own forum report December 15, 2025 as the last day, and booked exams were cancelled. **We found no official notice.** Check with Pearson VUE before you study for it. The [vSphere 8 topics](vcp-dcv/index.md) are still useful for daily work.

## Look around on a host

```bash
esxcli system version get
esxcli network nic list
esxcli storage core device list
```

These commands only read. They change nothing.

Sources: [Administrator](https://docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide), [Architect](https://docs.broadcom.com/doc/vmware-cloud-foundation-architect-exam-guide), [Support](https://docs.broadcom.com/doc/vmware-cloud-foundation-support-exam-guide), [vSphere Foundation Administrator](https://docs.broadcom.com/doc/vmware-vsphere-foundation-administrator-exam-guide), [vSphere Foundation Support](https://docs.broadcom.com/doc/vmware-vsphere-foundation-support-exam-guide), [forum thread](https://community.broadcom.com/vci/discussion/exam-2v0-2123-retired).
