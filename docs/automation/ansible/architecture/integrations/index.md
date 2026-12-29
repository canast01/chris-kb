---
tags:
  - ansible
  - architecture
description: "Connect Ansible to VMware, HashiCorp Vault, GitHub Actions, Jenkins, ServiceNow, network devices and Active Directory."
---
# Ansible — Integrations

<div class="kb-summary">
Connect Ansible to other systems without putting passwords in the wrong place.

*Applies to: ansible-core 2.x and the collections named below*
</div>

```d2
direction: right

t: "Git, GitHub Actions\nor Jenkins"
a: "Ansible"
v: "HashiCorp Vault:\npasswords"
s: "ServiceNow:\nchange"
h: "Servers, vCenter,\nnetwork devices"

t -> a: starts it
a -> v: reads a password
a -> s: opens and closes
a -> h: makes the change
```

## Rules for every connection

- **No passwords in a playbook.** Read them from a vault
- Put `no_log: true` on tasks that handle a password
- **Keep SSH host checks on.** They [protect you against a fake server](https://docs.ansible.com/projects/ansible/latest/inventory_guide/connection_details.html). An older version of this page turned them off
- Fix the version of each collection in `requirements.yml`, so an update can't surprise you

## VMware

```bash
ansible-galaxy collection install community.vmware
pip install -r ~/.ansible/collections/ansible_collections/community/vmware/requirements.txt
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: Could not find a version that satisfies the requirement ...` | Can pip reach PyPI? Does the collection support your Python version? |

## HashiCorp Vault

```bash
ansible-galaxy collection install community.hashi_vault
pip install hvac
```

For the KV version 2 store, use the [`vault_kv2_get`](https://docs.ansible.com/projects/ansible/latest/collections/community/hashi_vault/vault_kv2_get_lookup.html) lookup:

```yaml
vars:
  db_password: "{{ lookup('community.hashi_vault.vault_kv2_get', 'prod/db', engine_mount_point='secret', url='https://vault.example.com').secret.password }}"
```

`prod/db` is the path **without** `data/`. The lookup adds that itself.

## GitHub Actions

Save the host keys of your servers as a secret, once, after you checked them:

```yaml
- name: Run the playbook
  env:
    SSH_KNOWN_HOSTS: ${{ secrets.SSH_KNOWN_HOSTS }}
    VAULT_PASSWORD: ${{ secrets.ANSIBLE_VAULT_PASSWORD }}
    ANSIBLE_VAULT_PASSWORD_FILE: ${{ runner.temp }}/vault_pass
  run: |
    install -d -m 700 ~/.ssh
    printf '%s\n' "$SSH_KNOWN_HOSTS" >> ~/.ssh/known_hosts
    (umask 077; printf '%s' "$VAULT_PASSWORD" > "$ANSIBLE_VAULT_PASSWORD_FILE")
    ansible-playbook -i inventory/prod/ site.yml --extra-vars "version=$GITHUB_SHA"

- name: Remove the password file
  if: always()
  run: rm -f "${{ runner.temp }}/vault_pass"
```

## Jenkins

```groovy
withCredentials([sshUserPrivateKey(credentialsId: 'ansible-key', keyFileVariable: 'KEY')]) {
  sh 'ansible-playbook -i inventory/prod/ site.yml --private-key "$KEY"'
}
```

**Use single quotes around the command.** With double quotes, [Jenkins puts the secret itself in the command](https://www.jenkins.io/doc/book/pipeline/jenkinsfile), and others on the server can see it.

## ServiceNow

```bash
ansible-galaxy collection install servicenow.itsm
```

```yaml
- name: Open a change
  servicenow.itsm.change_request:
    instance: &snow
      host: https://example.service-now.com
      username: "{{ snow_user }}"
      password: "{{ snow_password }}"
    state: new
    type: standard
    short_description: "Automated patching {{ ansible_facts['date_time']['date'] }}"
    assignment_group: "Linux Operations"
  register: change
  delegate_to: localhost
  run_once: true

- name: Close the change
  servicenow.itsm.change_request:
    instance: *snow
    sys_id: "{{ change.record.sys_id }}"
    state: closed
    assignment_group: "Linux Operations"
    close_code: successful
    close_notes: "Completed successfully"
  delegate_to: localhost
  run_once: true
```

- Your ServiceNow may not allow a jump from `new` to `closed`. Then go through [each state](https://galaxy.ansible.com/ui/repo/published/servicenow/itsm/docs/incident_management): `scheduled`, `implement`, `review`, `closed`
- **Close it as successful only if the work succeeded.** Put the work in a `block` with a `rescue` part that writes the failure in the change

## Network devices

```ini
# inventory
[ios_routers]
router01 ansible_host=10.0.0.1

[ios_routers:vars]
ansible_network_os=cisco.ios.ios
ansible_connection=ansible.netcommon.network_cli

[eos_switches]
switch01 ansible_host=10.0.1.1

[eos_switches:vars]
ansible_network_os=arista.eos.eos
ansible_connection=ansible.netcommon.httpapi
ansible_httpapi_use_ssl=true
ansible_httpapi_validate_certs=true
```

```yaml
- name: Save the running config
  cisco.ios.ios_config:
    backup: true
    backup_options:
      dir_path: /srv/ansible/network-backups/
      filename: "{{ inventory_hostname }}.cfg"
```

These files hold secrets, such as password hashes. Limit who can read the folder.

## Active Directory

```yaml
- name: Create the computer account
  microsoft.ad.computer:
    name: "{{ inventory_hostname_short }}"
    dns_hostname: "{{ ansible_facts['fqdn'] }}"
    path: "OU=Servers,DC=example,DC=com"
    state: present
  delegate_to: dc01.example.com

- name: Is this server in the domain already?
  ansible.builtin.command: realm list --name-only
  register: joined
  changed_when: false

- name: Join the domain
  ansible.builtin.command:
    cmd: "realm join --user={{ ad_join_user }} {{ ad_domain }}"
    stdin: "{{ ad_join_password }}"
  when: ad_domain not in joined.stdout_lines
  no_log: true
```

The check in the middle makes it safe to run the playbook twice. More about the join: [Linux directory integration](../../../../compute/linux/directory-integration/index.md).

## Nagios

```yaml
- name: No alerts for one hour
  community.general.nagios:
    action: downtime
    minutes: 60
    host: "{{ inventory_hostname }}"
    services: "{{ item }}"
    author: ansible
    comment: "Planned maintenance"
  loop: [host, all]
  delegate_to: nagios.example.com
```

`all` covers the services but [not the host itself](https://docs.ansible.com/ansible/latest/collections/community/general/nagios_module.html). That's why the task runs twice. It must run **on the Nagios server**, so `delegate_to` is needed.

## Next

- [Design Standards](../design-standards/index.md)
- [Encryption and secrets](../../security/encryption/index.md)
