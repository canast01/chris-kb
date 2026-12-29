---
tags:
  - ansible
  - faq
  - operations
description: "Short answers to common questions about Ansible: versions, AWX, secrets, exit codes, Windows, tags and check mode."
---
# Ansible — Frequently Asked Questions

<div class="kb-summary">
Short answers to the questions that people ask most.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
q: "Your question"
a: "Short answer here"
p: "Full page"
q -> a -> p
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Versions

**Q: Should I install `ansible` or `ansible-core`?**
A: `ansible` has many collections in it and is easy to start with. `ansible-core` is small, and you choose the collections and their versions yourself. That's better for a team. See [Design Standards](../architecture/design-standards/index.md#fixed-versions).

**Q: Which version should I use?**
A: One that still gets security fixes. In December 2026, that's ansible-core 2.22 or 2.21. See the [Release Notes](../release-notes.md).

**Q: Should I start with AWX?**
A: Be careful. The last release is from July 2024, and releases are paused. Ansible Automation Platform is the product with support.

## Running

**Q: My pipeline is green, but nothing changed. Why?**
A: Maybe no server matched. Ansible then ends with code 0. Check the number of servers with [this playbook](scripts/index.md#check-all-servers).

**Q: Is `--check` safe?**
A: Mostly. Modules then don't change anything. But a task with `check_mode: false` runs for real, and tasks that depend on earlier ones can fail or be skipped. `--diff` can also show secrets.

**Q: How do I run on one server only?**
A: Use `--limit web01.example.com`. Add `--list-hosts` first, to see what it matches.

**Q: Can I go on from the task that failed?**
A: `--start-at-task "<name>"` skips everything before it, also tasks that set variables. It's safer to write tasks that you can repeat, and to run it all again.

**Q: Why did my handler not run?**
A: Handlers run only after a change, and at the end of the play. If a later task fails, they don't run. Use `--force-handlers`, or `meta: flush_handlers` at the right place.

## Secrets

**Q: Can I put passwords in Git?**
A: Only if they're encrypted with Ansible Vault, and the vault password is somewhere else. A secret manager is better. See [Encryption](../security/encryption/index.md).

**Q: Can I give a password with `-e`?**
A: No. Others on the same computer can see it in the list of processes, and it stays in your shell history.

## Windows

**Q: Does Ansible work with Windows?**
A: Yes, for servers that it changes. The control node must be Linux, macOS or WSL. See [Windows](../security/authentication/index.md#windows).

## See also

- [Common Issues](../troubleshooting/common-issues/index.md)
- [How It Works](../architecture/how-it-works/index.md)
