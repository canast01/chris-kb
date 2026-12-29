---
tags:
  - ansible
  - security
description: "Protect Ansible itself: control node, collections, fact cache, logs and the platform, and change SSH settings on servers without locking people out."
---
# Ansible — Hardening

<div class="kb-summary">
How to protect the control node and the platform, and how to change SSH safely with Ansible.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
c: "Control node\nfew people, updates"
g: "Project\nreview, fixed versions"
s: "Secrets\nvault, no_log"
r: "Runs\ntest first, log"
c -> g -> s -> r
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** root on the control node, and an administrator for the platform
- **Changes:** SSH and firewall settings can lock everybody out. Read the section about SSH first
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory

!!! danger "Did you use an old version of this page?"
    It had a block that changed security, service, SSH and firewall settings all at once. It turned off SSH sign-in with a password and limited who could use SSH, **without testing an allowed key first**. We removed it.

    If somebody used it, **keep every open session open**, and tell the server and security teams. From a **separate** session, test an allowed account, the emergency access and the important services. Don't restart SSH or the server until you know that a new sign-in works.

## The Control Node

Whoever controls this computer controls all your servers.

- [ ] Only the people who need it can sign in, with a second factor
- [ ] It does nothing else: no web server, no mail
- [ ] It gets security updates, and so does Ansible. See the [support dates](../../release-notes.md)
- [ ] The disk is encrypted
- [ ] It's in your backup, but **keys and vault passwords are in a secret manager**

## The Settings

```bash
ansible-config dump --only-changed
```

| Setting | Should be |
|---|---|
| `HOST_KEY_CHECKING` | Not in the list, or `True` |
| `DEFAULT_BECOME` | Not in the list |
| `DEFAULT_LOG_PATH` | A file that only the Ansible team can read |
| `CACHE_PLUGIN_CONNECTION` | **Not in `/tmp`** |

Facts can have user names, addresses and versions in them. If you keep them in files, use a private folder. Others could also **change** files in `/tmp`, and so change your runs.

## Collections and Roles

Code from Galaxy runs with the rights of your Ansible account.

- Fix the version in `requirements.yml`
- For Red Hat's own collections, use the certified ones from automation hub
- Compare the installed files with the server:

```bash
ansible-galaxy collection verify -r requirements.yml -p collections
```

This finds files that somebody changed. It doesn't tell you if the collection itself is good.

## Logs

- Write a log: `log_path` in `ansible.cfg`, or the platform's log. Send it to your log server
- Look for runs outside your working hours, runs from unknown accounts, and changes without a ticket
- Logs can have secrets in them. Keep them private

## Change SSH on Servers, Safely

1. **Make a list** of everybody and everything that signs in: people, backups, monitoring, emergency accounts, and Ansible itself
2. Keep a session open, and test the console
3. Change **one** test server first. Change SSH and the firewall on different days
4. Let `sshd` check the file before it's used:

    ```yaml
    - name: Change SSH, one server at a time
      hosts: "{{ target }}"
      become: true
      serial: 1
      max_fail_percentage: 0
      tasks:
        - name: Turn off sign-in with a password
          ansible.builtin.lineinfile:
            path: /etc/ssh/sshd_config
            regexp: '^#?PasswordAuthentication'
            line: PasswordAuthentication no
            insertbefore: BOF
            validate: /usr/sbin/sshd -t -f %s
            backup: true
          notify: Reload SSH

        - name: Reload now
          ansible.builtin.meta: flush_handlers

        - name: Close the old connection
          ansible.builtin.meta: reset_connection

        - name: Does a new sign-in work?
          ansible.builtin.ping:
      handlers:
        - name: Reload SSH
          ansible.builtin.systemd_service:
            name: sshd
            state: reloaded
    ```

5. **From another computer, test each allowed account.** The playbook tests only the Ansible account
6. Check what SSH really uses: `sudo sshd -T | grep -i passwordauthentication`. A file in `/etc/ssh/sshd_config.d/` can win

**A file without mistakes can still lock people out.** If the last task fails, use your open session and put the backup file back.

## Ansible Automation Platform

- [ ] Only the gateway can be reached by users. The database can't
- [ ] The certificate is from your own CA, not the one from the installer
- [ ] People sign in through your directory, with a second factor
- [ ] No tokens that are [valid for 1000 years](../authentication/index.md#ansible-automation-platform)
- [ ] Credentials come from a secret manager, or are only in the platform
- [ ] Production jobs have an approval step
- [ ] Execution environments have a fixed tag, and you make them new each month for updates

## Verify

- [ ] `ansible-config dump --only-changed` shows no surprise
- [ ] `ansible-galaxy collection verify` finds no changed files
- [ ] A person outside the team can't read the project, the key or the log

## See also

- [Access Control](../access-control/index.md)
- [Encryption](../encryption/index.md)
