---
tags:
  - ansible
  - operations
description: "What to back up for Ansible and Ansible Automation Platform, how to do it for containers, OpenShift and RPM, and how to test a restore."
---
# Ansible — Backup & Restore

<div class="kb-summary">
What you must save, what you can build again, and how to test it.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

```d2
direction: right
g: "Project in Git\non a second server too"
s: "Keys and vault password\nin a secret manager"
p: "Platform\ndatabase and SECRET_KEY"
t: "Test the restore\non another server"
g -> t
s -> t
p -> t
```

!!! note "What was checked"
    The facts come from the Ansible and Red Hat documentation, read in December 2026. Commands and playbooks marked **tested** ran with ansible-core 2.22.1 on one computer, with made-up servers. **Nothing was run on real servers, on Windows, or on Ansible Automation Platform.** Try it on a test server first.

## Before you begin

- **Access:** the control node, or an administrator for the platform
- **Changes:** a backup only reads, but the file has secrets in it. **A restore replaces data**
- **Names:** replace anything in `<angle_brackets>` with your own value. `inventory/prod` stands for your own inventory

## What to Save

| What | How | Without it |
|---|---|---|
| The project | Git, with a real backup of the Git server | You lose your playbooks |
| SSH keys, vault passwords | Secret manager | **You can't open the vault files again** |
| Versions | `requirements.yml` and the execution environment file, in Git | You get other versions |
| Platform database | See below | You lose jobs, users and credentials |
| **`SECRET_KEY` of the platform** | In the platform backup. Check it | **All credentials in the database are lost** |

You don't need to save the installed collections or the fact cache. Ansible can make them again.

**A mirror of a Git repository isn't a backup.** If somebody deletes a branch, the mirror deletes it too.

## Save the Installed Versions

```bash
ansible --version
ansible-galaxy collection list
pipx runpip ansible freeze > ansible-python-packages.txt
```

## Platform in Containers

Go to the folder of the installer, with the **same inventory file** as for the installation:

```bash
ansible-playbook -i <inventory_file> ansible.containerized_installer.backup
```

It saves the databases, settings and data, normally in `./backups`. Then:

1. Copy the files to **another** place, encrypted. They have secrets in them
2. Save the inventory file and your certificates too. **The restore doesn't bring back certificates or database passwords**

Restore:

```bash
ansible-playbook -i <inventory_file> ansible.containerized_installer.restore
```

!!! danger "A restore replaces the data of the platform"
    It needs a platform that **works**, installed with the same version. It isn't a tool to build a broken server again. Read [Red Hat's page](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.7/administer-back_up_and_restore_your_containerized_deployment) first.

If the database is on another server, or is a cloud service, back it up there.

## Platform on OpenShift

```yaml
apiVersion: aap.ansible.com/v1alpha1
kind: AnsibleAutomationPlatformBackup
metadata:
  name: backup-<date>
  namespace: <namespace>
spec:
  no_log: true
  deployment_name: <platform_name>
```

```bash
oc apply -f backup.yml
oc get ansibleautomationplatformbackup -n <namespace>
oc get pvc -n <namespace>
```

The backup is in a volume **in the same cluster**. Copy it to another place. To restore, create an `AnsibleAutomationPlatformRestore`. See [Red Hat's page](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.7/administer-assembly_aap_recovery).

## Platform From RPM (2.6 and Older)

```bash
sudo ./setup.sh -b
```

`./setup.sh -r` restores. Version 2.7 doesn't have this installer any more.

## AWX

The operator has `AWXBackup` and `AWXRestore`. **A data dump or `awx export` isn't a full backup.** `awx export` gives you the settings, but not the passwords.

## Test the Restore

Twice a year, on a **separate** server that can't reach production:

1. Install the same version
2. Restore the backup
3. **Turn off all schedules before the test server can reach any network.** If not, it starts real jobs on real servers
4. Start a job that uses a credential. This proves that `SECRET_KEY` is right
5. Write down how long it took

## Verify

- [ ] The newest backup is less than one day old, and in another place
- [ ] You can open one vault file with the password from the secret manager
- [ ] The last restore test was less than six months ago

## See also

- [Install and upgrade](../install-upgrade/index.md)
- [Encryption](../../security/encryption/index.md)
