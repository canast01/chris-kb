---
tags:
  - certification
  - vmware
  - reference
description: "A six-week study plan for a VMware exam, built from the exam guide, with labs and a go or no-go check."
---
# VMware — Review Plan

<div class="kb-summary">
A simple study plan that you can change to fit your exam and your time.

*Applies to: vSphere 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Exam guide"
b: "Rate yourself\non each topic"
c: "Lab and read\n(weak topics first)"
d: "Practice test"
e: "Ready?" {shape: diamond}
f: "Book the exam"
a -> b -> c -> d -> e
e -> c: "no"
e -> f: "yes"
```

## Six weeks, as an example

| Week | Do |
|---|---|
| 1 | Read the exam guide. Rate yourself from 1 to 3 on **every** topic |
| 2–4 | One group of topics each week, weakest first. Half reading, half lab |
| 5 | Practice test. Then study only what went wrong |
| 6 | Repeat the weak topics, do one more test, and rest the day before |

Need more time? Make weeks 2 to 4 longer, and not the last week.

## Labs

- The vendor's [Hands-on Labs](https://labs.hol.vmware.com/) are free and run in a browser
- **Do each task yourself.** Watching a video feels like learning, but you remember less
- Break something on purpose, and find the cause. Troubleshooting questions need exactly this

## Are you ready?

- [ ] You rate yourself 2 or 3 on every topic
- [ ] You can explain **why the wrong answers are wrong**
- [ ] You finish a practice test with time left
- [ ] Your material is for the same exam code and version

Source for exam names and codes: always the vendor's own exam guide, for example [this one for networking](https://docs.broadcom.com/doc/vcap-networking-exam-guide). They change often.
