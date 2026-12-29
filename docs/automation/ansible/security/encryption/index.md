---
tags:
  - ansible
  - security
description: "Protect secrets with Ansible Vault: encrypt files, vault passwords, change a vault password safely, no_log, and secret managers."
---
# Ansible — Encryption

<div class="kb-summary">
How to keep passwords out of Git, out of logs and out of the process list.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
v: "vault.yml\nencrypted, in Git"
p: "Vault password\nin a secret manager"
a: "ansible-playbook"
s: "Server\ngets the real value"
v -> a
p -> a
a -> s: "no_log: true"
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** the project folder and the vault password
- **Changes:** encrypting a file changes it. If you lose the vault password, **nobody can open the file again**
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory

## Which Way?

| Way | Good for |
|---|---|
| **A secret manager**, such as HashiCorp Vault | Teams. You see who read what, and a change is easy. See [Integrations](../../architecture/integrations/index.md#hashicorp-vault) |
| **Ansible Vault** | Small projects, and passwords that rarely change |

Ansible Vault protects the file **on the disk and in Git**. During a run, the values are open in memory, and a template writes them to the server as normal text.

## Encrypt a File

```bash
ansible-vault create --vault-id prod@prompt inventory/prod/group_vars/db/vault.yml
ansible-vault edit   --vault-id prod@prompt inventory/prod/group_vars/db/vault.yml
```

Use two files, so that you can still search for the names:

```yaml
# vault.yml (encrypted)
vault_db_password: the-real-password

# vars.yml (normal text)
db_password: "{{ vault_db_password }}"
```

- `prod` is a label. With different labels and passwords for test and production, a mistake can't open the wrong file
- Your editor can leave copies behind, such as swap files. See [Ansible's tips](https://docs.ansible.com/projects/ansible/latest/vault_guide/vault_encrypting_content.html)

## Encrypt One Value

Let Ansible ask for it:

```bash
ansible-vault encrypt_string --vault-id prod@prompt --prompt --name vault_db_password
```

**Don't write the secret in the command.** It stays in your shell history.

## The Vault Password

```bash
ansible-playbook site.yml -i inventory/prod --vault-id prod@prompt
ansible-playbook site.yml -i inventory/prod --vault-id prod@<script>-client
```

A script can ask your secret manager for the password. If its name ends in `-client`, Ansible also gives it the label. See [Ansible's page](https://docs.ansible.com/projects/ansible/latest/vault_guide/vault_managing_passwords.html).

If you must use a file: mode `0600`, **not** in the project, and in `.gitignore`.

## Change the Vault Password

!!! warning "ansible-vault rekey can stop halfway"
    It changes one file after the other. In our test, one file in the list wasn't encrypted. Ansible stopped there: the files before it had the **new** password, the files after it still had the **old** one. **Keep both passwords until every file is checked.**

1. Commit everything, so that you can go back
2. Make the list, and check that **every** file opens with the old password. If the list has 0 files, something is wrong:

    ```bash
    grep -rl '^\$ANSIBLE_VAULT;' inventory roles > vault-files.txt
    wc -l vault-files.txt
    while IFS= read -r f; do
      ansible-vault view --vault-id prod@<old_password_file> "$f" > /dev/null || echo "PROBLEM: $f"
    done < vault-files.txt
    ```

3. No problems? Change them:

    ```bash
    while IFS= read -r f; do
      ansible-vault rekey --vault-id prod@<old_password_file> --new-vault-id prod@<new_password_file> "$f" \
        || { echo "STOPPED at $f"; break; }
    done < vault-files.txt
    ```

4. Do step 2 again, with the **new** password file
5. Commit. Change the password in your pipeline. Keep the old password: **older commits still need it**

This list has only files that are encrypted as a whole. Single values from `encrypt_string` are inside normal files, and `rekey` can't change them. Find them with `grep -rl '!vault' inventory roles`, and make them again.

**A new vault password doesn't help if the old one was stolen.** The thief can open the old commits. Change the secrets themselves.

## Keep Secrets Out of the Output

```yaml
- name: Write the settings with the password
  ansible.builtin.template:
    src: app.conf.j2
    dest: /etc/app/app.conf
    owner: root
    group: app
    mode: "0640"
  no_log: true
  diff: false
```

- `diff: false` is important: `--diff` would show the content of the file
- Since ansible-core 2.22, Ansible also hides vault values by itself, as `$REDACTED$`. Keep `no_log`: a changed copy of the secret, or another tool's log, isn't covered
- Use a module that takes the password as an option, such as `community.mysql.mysql_user`. Don't build a command with the password in it

## The Way to the Servers

| Connection | Encrypted? |
|---|---|
| SSH | Yes |
| WinRM over HTTPS | Yes |
| WinRM over HTTP with Kerberos | Yes, the messages |
| WinRM over HTTP with Basic | **No. Don't use it** |

## Ansible Automation Platform

The platform encrypts credentials in its database [with AES-256](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.6/secure-ref_aap_operational_secrets). The key is the file `SECRET_KEY`. **Without this key, a database backup can't give you the credentials back.** See [Backup](../../operations/backup-restore/index.md).

## Verify

- [ ] [This script](../../operations/scripts/index.md#find-secrets-that-are-not-encrypted) finds no open files
- [ ] The vault password isn't in Git
- [ ] A run with `-v --diff` shows no secret

## See also

- [Procedures: change a password](../../operations/procedures/index.md#change-a-password-in-an-app)
- [Hardening](../hardening/index.md)
