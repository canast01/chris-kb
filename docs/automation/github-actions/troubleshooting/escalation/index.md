---
tags:
  - github-actions
  - troubleshooting
search:
  boost: 1.5
description: "What to do first when GitHub Actions blocks everyone or a secret was seen, what to collect, and how to get help from GitHub Support."
---
# GitHub Actions — Escalation

<div class="kb-summary">
What to do in an emergency, what to collect, and how to get help from GitHub.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: down
q: "Was a secret seen,\nor an action attacked?" {shape: diamond}
s: "Security team\nright now"
g: "Problem at GitHub?" {shape: diamond}
w: "Wait, and tell\nthe others"
c: "Collect facts,\nopen a ticket"
q -> s: "yes"
q -> g: "no"
g -> w: "yes"
g -> c: "no"
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- **Access:** read access for the logs. Admin or owner for the emergency steps
- **Changes:** before you delete or cancel something, save the logs
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

## A Secret Was Seen

Do this in this order. **Call your security team first**, and let them lead.

1. **Make the old secret useless** in the system where it's used: AWS, the database, the registry. This is the only step that really stops a thief. Know what stops working when you do it.
2. Turn off the workflow, so that it can't happen again: `gh workflow disable <file.yml>`.
3. **Save the log** for the security team: `gh run view <run-id> --log > incident.log`. Keep this file private, because the secret is in it.
4. Only then delete the log at GitHub. **Deleting it isn't enough**: someone can have a copy.
5. Look in the other system for sign-ins that you don't know.
6. Make a new secret, [save it](../../operations/procedures/index.md#change-a-secret), repair the workflow, and turn it on.

If an **action** was attacked, think of **all** secrets that its jobs could use, and of the runners of your own that it ran on. Build those machines new.

## Is It GitHub?

```bash
curl -fsS https://www.githubstatus.com/api/v2/summary.json | jq -r '.components[] | select(.status != "operational") | "\(.name): \(.status)"'
```

If you see `Actions` or `API Requests`, wait. Tell the others. **Don't change workflows, secrets or runners**: you would have two problems afterwards.

**You must deploy now?** Use the written way to do it by hand, with the same approval. If you have no such way, write one before the next time.

## Who Can Help?

| Problem | Ask |
|---|---|
| Your workflow, your script, your tests | The team that owns the repository |
| Your own runner, network, proxy | The team that owns the machine or the network |
| Cloud sign-in | The team that owns the cloud account |
| A bug in an action | The *Issues* page of that action |
| A bug in the runner | [actions/runner](https://github.com/actions/runner/issues) |
| GitHub itself | [GitHub Support](https://support.github.com/) |
| No paid plan | [GitHub Community](https://github.com/orgs/community/discussions) |

GitHub Support **doesn't** write scripts, and doesn't repair settings of your cloud, proxy or Kubernetes.

## Collect This

- [ ] The full links of 2 or 3 failed runs, and of the last good one
- [ ] The exact error text
- [ ] When it started, with the time zone
- [ ] Does it happen always, or sometimes? On GitHub's runners, on yours, or on both?
- [ ] What changed before it
- [ ] For your own runner: version, operating system, and the files from `_diag` of that time

```bash
gh run view <run-id> --json url,event,headSha,createdAt,conclusion,jobs > run.json
gh api repos/OWNER/REPO/actions/runs/<run-id>/logs > logs.zip
```

!!! danger "Look for secrets before you send it"
    Open the files, and look for passwords, tokens, and names of servers and customers. If you find a secret, **don't send the file**. Go to [A Secret Was Seen](#a-secret-was-seen).

    GitHub writes that a file in a ticket gets a link that **anyone can open without signing in**, if they know the link. So send only what is needed. **Never put a secret into a public issue or discussion.**

## Open a Ticket

1. Sign in at [support.github.com](https://support.github.com/), and choose **open a support ticket**. You see this link only with a paid plan.
2. Write in the subject what doesn't work, and since when. For example: *Actions: all jobs on self-hosted runners wait since 29 December, 08:10 UTC*.
3. Write how many people it stops, and what you tried.
4. Add the links and files from the list. A file can have 50 MB.
5. Keep the number of the ticket. All answers are in English.

## Don't Do This

| Don't | Because |
|---|---|
| Cancel all runs at once | Deployments can stop in the middle |
| Set `write-all`, or a `*` in a cloud rule, "only for a test" | People forget it, and it stays open |
| Remove the required checks so that people can merge | Broken code then reaches production. If you must, let two people decide, and write down when it comes back |
| Turn off the certificate check of the runner | Someone could read and change the traffic |

## Verify

- [ ] New runs are green, in more than one repository
- [ ] All emergency changes are undone
- [ ] You wrote down the cause, and what would have helped

## See also

- [Diagnostics](../diagnostics/index.md)
- [GitHub: create a ticket](https://docs.github.com/en/support/contacting-github-support/creating-a-support-ticket)
