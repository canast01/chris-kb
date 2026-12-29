---
tags:
  - python
  - security
description: "Give each Python job its own account with only the rights it needs, on the server and in the systems it talks to, and check it twice a year."
---
# Python Automation — Access Control

<div class="kb-summary">
Give each job its own account, with only the rights that it needs.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
direction: right
j: "One job"
l: "Its own account\non the server"
a: "Its own account\nin the target"
r: "Read only"
w: "May change\nthese items"
j -> l
j -> a
a -> r: "Reports"
a -> w: "Changes"
```

!!! note "What was checked"
    The facts come from the [Python](https://docs.python.org/3/), [pip](https://pip.pypa.io/en/stable/) and [requests](https://requests.readthedocs.io/en/latest/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** an administrator of the server and of the target system
- **Changes:** test the job after you remove a right. Keep a note of the old rights
- **Names:** replace anything in `<angle_brackets>` with your own value. The examples use the folder `/opt/automation/<project>` and the account `automation`

## The Rules

1. **One account for each job.** Then you can see in the logs who did what, and turn off one job without breaking the others.
2. **Never a person's account.** The job stops when that person leaves, and has all their rights.
3. **Reports only read.** If a job makes a report and changes things, split it into two.
4. **Limit it to some items** where the system can do that, such as one folder or one project.
5. **Give each account an owner and an end date.**

## On the Server

The script runs as an account without a login, and can't change its own code. See [Put a script on a server](../../operations/procedures/index.md#put-a-script-on-a-server).

Check it:

```bash
systemctl show <job>.service -p User
runuser -u automation -- test -w /opt/automation/<project> && echo "can change its own code"
sudo -l -U automation
systemd-analyze security <job>.service
```

- `User=` must not be empty. Empty means root
- The second command should print nothing
- `sudo` rights should be none, or a few exact commands. A command with `*` in it often gives more than you think

If the job needs one thing as root, put only that part in its own small service. Don't run the whole script as root.

## In the Target System

Find out what the job really needs. Read the code, and list each call. Then make a role with only these rights.

For AWS, test it without changing anything:

```bash
aws sts get-caller-identity
aws iam simulate-principal-policy \
  --policy-source-arn <role_arn> \
  --action-names s3:GetObject s3:DeleteObject \
  --resource-arns <bucket_arn>/*
```

Look for `allowed` where you want it, and `implicitDeny` where you don't. The simulation doesn't know every rule, so test the real job too.

## Who Can Change the Code?

Whoever can change the script has all of its rights. So protect the repository too:

- Each change needs a review by a second person
- Only a few people can change the main branch and the tags
- Only a few people can log in to the automation server

## Check It Twice a Year

- [ ] Does each job still run, and does someone still need it?
- [ ] Does each account have an owner who still works here?
- [ ] Does it have rights that it never uses?
- [ ] Did someone log in with it by hand?

Remove what nobody needs. First turn it off for a few weeks, then delete it.

## Verify

- The job works with the smaller role
- Something that it must not do is refused. Try it
- The target's log shows the job's own account

## See also

- [Authentication](../authentication/index.md)
- [Hardening](../hardening/index.md)
- [Procedures](../../operations/procedures/index.md)
