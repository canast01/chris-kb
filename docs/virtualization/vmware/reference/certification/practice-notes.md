---
tags:
  - certification
  - vmware
  - reference
description: "A template for notes after a VMware lab or practice test, with one worked example about vSphere HA."
---
# VMware — Practice Notes

<div class="kb-summary">
What to write down after each lab or practice test, so that you remember it.

*Applies to: vSphere 8 and 9*
</div>

## The template

Write it on the same day, in your own words:

| Question | Your note |
|---|---|
| What did I try to do? | |
| What did I expect? | |
| What happened? | |
| Why? | |
| Where does the vendor explain it? | Link |
| How do I check it next time? | |

## An example

| Question | Note |
|---|---|
| What did I try to do? | Start one more VM in a small cluster with vSphere HA |
| What did I expect? | It starts, because the hosts had free memory |
| What happened? | *Insufficient resources to satisfy configured failover level* |
| Why? | **Admission control** keeps room free for a failed host. It counts reservations, and not what's really used |
| How do I check it next time? | Look at the cluster's HA settings and the VMs' reservations first |

## Rules

- Write about ideas and labs, and **never real exam questions**
- If your note and the vendor's documentation disagree, test it in the lab
- Read your notes again after a day, a week and a month

Source for exam names and codes: always the vendor's own exam guide, for example [this one for networking](https://docs.broadcom.com/doc/vcap-networking-exam-guide). They change often.
