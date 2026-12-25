---
tags:
  - servicenow
  - cmdb
description: "System inventory: the fields that matter, where they come from, read servers with Ansible and PowerCLI, compare the lists with ServiceNow, and a weekly check."
---
# System Inventory Management

<div class="kb-summary">
Which information each server needs, where it comes from, and how to check every week that nothing is missing.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

v: "vCenter, AWS, Azure"
m: "Monitoring"
b: "Backup"
s: "ServiceNow"
c: "Compare"
g: "Gaps, with\nname and date"

v -> c
m -> c
b -> c
s -> c
c -> g
```

## Fields that matter

| Field in ServiceNow | Example | Comes from |
|---|---|---|
| Name (`name`) | `app01` | Discovery |
| Class (`sys_class_name`) | Linux Server | Discovery |
| Serial number (`serial_number`) | | Discovery |
| Address (`ip_address`) | `10.20.30.41` | Discovery |
| System, version (`os`, `os_version`) | | Discovery |
| Status (`operational_status`) | Operational | Process |
| **Owner** (`owned_by`) | A person | By hand |
| **Support group** (`support_group`) | `Linux operations` | By hand |
| **Importance** | Business critical | By hand |
| Environment | Production, test | By hand or from the name |
| Last seen (`last_discovered`) | | Discovery |

Nobody should type in what a machine can read. Then there's time for the bold ones.

## Read servers

**vSphere**

```powershell
Get-VM | Select-Object Name, PowerState, NumCpu, MemoryGB, @{N='System'; E={$_.Guest.OSFullName}}, @{N='IP'; E={$_.Guest.IPAddress -join ' '}}, VMHost |
  Export-Csv .\vms.csv -NoTypeInformation
```

**Linux with Ansible**

```bash
ansible all -i inventory/production -m ansible.builtin.setup \
  -a 'filter=ansible_distribution*,ansible_product_serial,ansible_default_ipv4' --become --tree ./facts
```

It writes one file for each server to `./facts`. Servers that can't be reached are in the output. Those are the interesting ones.

**AWS and Azure**

```bash
aws ec2 describe-instances --query "Reservations[].Instances[].[InstanceId, State.Name, InstanceType, PrivateIpAddress]" --output table
az vm list --show-details --query "[].{name:name, state:powerState, size:hardwareProfile.vmSize, ip:privateIps}" --output table
```

## Compare

Names from two lists, one per line:

```bash
norm() { tr 'A-Z' 'a-z' < "$1" | sed 's/\..*//; s/[[:space:]]*$//' | sort -u; }
comm -23 <(norm vcenter.txt) <(norm servicenow.txt)     # running, but not in ServiceNow
comm -13 <(norm vcenter.txt) <(norm servicenow.txt)     # in ServiceNow, but not running
```

The same with the lists from monitoring and backup finds servers that **nobody watches** or that **aren't backed up**. That's often the most important result.

## Each week

- [ ] New servers without an owner
- [ ] Servers not in monitoring or backup
- [ ] Not seen for more than 14 days
- [ ] Test servers whose end date has passed

Fifteen minutes. If it takes longer, the process for new servers is missing: [System Onboarding](../../lifecycle/system-onboarding/index.md).

## Sources

- [Ansible: setup](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/setup_module.html)
- [Stale rules](https://www.servicenow.com/docs/r/servicenow-platform/configuration-management-database-cmdb/t_CreateCMDBHealthStaleRule.html)

## See also

- [CMDB Data Quality and Management](../cmdb/index.md)
- [Asset Audit Process](../audit/index.md)
