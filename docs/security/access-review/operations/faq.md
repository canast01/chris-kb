---
tags:
  - access-review
  - faq
  - operations
description: "Short answers about access reviews: old sign-in dates, nested groups, reviewers who approve everything, and proof."
---
# Access Review: FAQ

<div class="kb-summary">
Short answers to common questions about access reviews.

*Applies to: Active Directory on Windows Server 2016 and later, and Linux servers*
</div>

## What to Do With an Unused Account

```d2
direction: down
a: "Account not used for 90 days"
b: "Does it have an owner\nwho still needs it?" {shape: diamond}
c: "Keep it. Record the reason"
d: "Disable it, with an approved change"
e: "Did anything stop working?" {shape: diamond}
f: "Turn it back on.\nFind out what uses it"
g: "Delete it later,\nas your policy says"
a -> b
b -> c: yes
b -> d: no
d -> e
e -> f: yes
e -> g: no
```

## The Lists

**Q: The last sign-in date looks wrong. Why?**
A: `LastLogonDate` comes from an attribute that Active Directory doesn't update at every sign-in. By default it can be 9 to 14 days behind. It is good enough to find accounts unused for months, not to prove what happened last week. For that, use the sign-in events on the domain controllers.

**Q: Why is the date empty?**
A: No sign-in is recorded for the account. A filter such as "older than 90 days" can miss these, so the [procedure](index.md) checks for empty dates too.

**Q: Someone has admin rights, but isn't in the admin group. How?**
A: They may be in a group that is inside the admin group. Run `Get-ADGroupMember` with and without `-Recursive`. Rights can also be given directly on an OU or a server, so check those as well.

**Q: Does `adminCount = 1` mean the account is an admin?**
A: Not by itself. It means the account is, or once was, in a protected group. The mark stays after the account is removed.

## The Reviewers

**Q: A reviewer approved everything in two minutes. Is that a problem?**
A: Yes. Auditors look for this. Send shorter lists, show what each group gives access to, and ask for a reason on admin access.

**Q: What if nobody answers?**
A: Remind them, then ask their manager. Agree before the review starts what happens to access that nobody confirms.

**Q: Can someone approve their own access?**
A: No. Pick another reviewer.

## The Changes

**Q: Should I delete an unused account?**
A: Disable it first. That is easy to undo. Deleting is not, unless the Recycle Bin was already on.

**Q: I disabled an account and something stopped. What now?**
A: Turn it back on with `Enable-ADAccount`, tell the owner, and record what uses it. It is a service account, even if nobody called it one.

**Q: How long must I keep the proof?**
A: This site can't tell you. It depends on your policy, contracts and local law. Ask your compliance team.

## See also

- [Access Review Procedures](index.md)
- [Access Review](../index.md)
