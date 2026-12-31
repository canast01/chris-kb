---
tags:
  - operations
  - security
description: "Check settings with CIS-CAT, map controls to standards, collect audit proof, manage exceptions, close gaps safely, and prepare for an external audit."
---
# Compliance Standards — Procedures

<div class="kb-summary">
Check your settings against a standard, collect proof, close gaps and get through an audit.

*Applies to: ISO/IEC 27001:2022, PCI DSS 4.0.1, NIST CSF 2.0, NIST SP 800-53 Rev. 5, CIS Controls 8.1 and SOC 2. Examples use CIS-CAT Pro Assessor 4, Windows, Linux and Ansible*
</div>

## Before you begin

- **Know the scope.** Which systems, places and period does the audit cover?
- **Reading is safe, fixing isn't.** Hardening settings can stop services. Test them, and use a change
- **Proof is sensitive.** It shows your weak points and can contain personal data. Store it where few people can read it
- **Don't change proof.** If something is wrong, add a note

```d2
direction: down
a: "What does the standard ask?"
b: "Do we do it, and can we prove it?" {shape: diamond}
c: "Save the proof"
d: "Can we fix it?" {shape: diamond}
e: "Test, change, check again"
f: "Exception with an owner,\nother protection and an end date"
a -> b
b -> c: yes
b -> d: no
d -> e: yes
e -> c
d -> f: not now
```

## Check Settings with CIS-CAT

CIS-CAT **Pro** needs a CIS SecureSuite membership. The free **Lite** version covers only a few systems, such as Windows 10 and 11, Chrome and Ubuntu.

1. Start with a test server. The check only reads, but it uses some CPU.
2. Run it and choose the benchmark and profile from the list:

```powershell
# Windows, as administrator, in the Assessor folder
.\Assessor-CLI.bat -i
```

```bash
# Linux, in the Assessor folder
sudo ./Assessor-CLI.sh -i
```

3. Choose the benchmark for **your** version, and the right role. A domain controller and a member server have different profiles. **Level 1** is meant for most systems. **Level 2** is stricter and breaks more.
4. Later, you can run it without questions. `-bi` writes a list of the benchmarks and profiles you have. Copy the names from there, because the file names change with every version:

```bash
sudo ./Assessor-CLI.sh -bi
sudo ./Assessor-CLI.sh -b "benchmarks/<file from the list>" -p "<profile from the list>" -html -rd /root/cis-reports
```

5. Go through the failed items. Some don't fit your servers. Write down why, and record an exception.

A score of 100% isn't the goal. A setting you don't use, with a written reason, is fine.

## Map Controls to Standards

1. Make one list of what you do, such as "MFA for all admins".
2. Next to each, write the numbers from each standard, **with the edition**. A control number without an edition is easily misread.
3. Use official mappings where they exist. CIS and NIST publish them for free.
4. A mapping shows that controls are **similar**, not equal. Read the full text before you tell an auditor that one covers the other.
5. Mark what has no control yet. Those are your gaps.

## Collect Proof

1. Ask what the auditor needs: which systems, which period, how many examples.
2. Export settings from the system itself. Include the system name and the date:

```powershell
# Windows: audit settings and local admins
$out = 'E:\Audit'
New-Item -ItemType Directory -Force $out | Out-Null
hostname | Out-File "$out\system.txt"
Get-Date -Format o | Out-File "$out\system.txt" -Append
auditpol /get /category:* | Out-File "$out\audit-policy.txt"
Get-LocalGroupMember -SID 'S-1-5-32-544' | Export-Csv "$out\local-admins.csv" -NoTypeInformation
Get-FileHash "$out\*" -Algorithm SHA256
```

```bash
# Linux: SSH settings and sudo rules
mkdir -p ~/audit && cd ~/audit
{ hostname; date --iso-8601=seconds; } > system.txt
sudo sshd -T | grep -Ei 'permitrootlogin|passwordauthentication|kbdinteractive' > ssh.txt
sudo grep -rhvE '^[[:space:]]*(#|$)' /etc/sudoers /etc/sudoers.d > sudo-rules.txt
sha256sum -- *
```

`Get-LocalGroupMember` doesn't work on a domain controller. Export the group from Active Directory there.

3. **Give a sample, not everything.** Exporting all sign-in events takes hours and hands over personal data that nobody asked for.
4. Name each file with the control, system and date. Remove passwords and keys.
5. Collect during the year. Next month's proof can't be made today, and last month's often can't either.

## Manage an Exception

Write down:

- Which rule isn't followed, on which systems, and why
- What could happen
- What protects you instead
- Who accepts the risk. This is the **business owner**, not the admin
- The end date

Look at open exceptions every three months. Don't let one renew itself.

An exception inside your company doesn't always count for the auditor. PCI DSS has its own form for *compensating controls*. Ask your assessor first.

## Close a Gap

1. Agree on what "done" looks like.
2. Test the change on a test system, and plan how to undo it.
3. With Ansible, look first at what would change:

```bash
ansible-playbook -i inventory/prod site.yml --tags cis-hardening --limit web01 --check --diff
```

`--check` doesn't change anything, but some tasks can't be checked this way and are skipped. `--diff` can show passwords.

4. In an approved change, run it on **one** server without `--check`. Test the service.
5. Continue in small groups. For SSH, sign-in and firewall settings, keep a second way in, such as the console.
6. Check again, save the proof, and close the gap.

How fast? Use [one table of deadlines](../../vulnerability-management/index.md#how-fast-to-fix) for all findings.

## Prepare for an External Audit

1. **Three months before:** confirm scope, dates and the edition of the standard. Check your proof for holes.
2. **Two months before:** do your own check. Close what you can, and write down the rest honestly.
3. **One month before:** collect policies, system lists, risk list, last year's findings and how they were closed.
4. Give auditors a separate place for files, and an account that can only read, with an end date.
5. Tell the team: answer what is asked, show what you really do, and say "I'll find out" if you don't know.
6. Afterwards, remove the auditors' access.

## Respond to Findings

1. Read it carefully. If a fact is wrong, say so with proof, right away.
2. Name an owner and a date for each one.
3. Fix the **cause**. If one server missed its updates, ask why nobody noticed.
4. Check other systems for the same problem.
5. Send proof, and wait until the auditor confirms before you close it.

Never create or change proof afterwards to answer a finding. That's worse than the finding.

## Keep the Control List Current

- Review it at least once a year, and after a big change
- Each control has one owner who still works there
- Don't delete old controls. Mark them with an end date
- Test links to the proof

## Verify

- [ ] Every control in scope has an owner, proof and a date
- [ ] Numbers belong to the current edition
- [ ] No exception is past its end date
- [ ] Few people can read the proof, and it contains no passwords
- [ ] Hardened systems were tested by their owners

## See also

- [Compliance Standards](../index.md)
- [Compliance FAQ](faq.md)
- [Security Audit Procedures](../../security-audit/operations/index.md)
- [CIS-CAT Pro command line](https://ciscat-assessor.docs.cisecurity.org/en/latest/CLI/)
- [CIS-CAT Lite](https://learn.cisecurity.org/cis-cat-lite)
- [Ansible: check mode and diff](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html)
