---
tags:
  - ansible
  - architecture
description: "Ansible is an agentless IT automation engine that automates provisioning, configuration management, application deployment, orchestration, and many other..."
---
# Ansible — How It Works

<div class="kb-summary">
Ansible is an agentless IT automation engine that automates provisioning, configuration management, application deployment, orchestration, and many other IT processes.

*Applies to: ansible-core 2.16+ (latest 2.22, Nov 2026) · Ansible Automation Platform 2.5–2.7*
</div>

 It uses SSH (or WinRM for Windows) to communicate with managed nodes, pushing small programs called modules to execute tasks, then removing them when complete. No agent daemon is required on any managed node.

---

## The Agentless Model

| Property | Agentless (Ansible) | Agent-Based (Puppet/Chef) |
|---|---|---|
| Node prerequisite | SSH + Python (or WinRM) | Agent installed and running |
| Control plane overhead | Minimal | Agent check-ins + CA infrastructure |
| Network exposure | Outbound SSH from control node | Inbound from nodes to master |
| Bootstrapping | Works on fresh OS installs immediately | Agent must be provisioned first |
| Update surface | Only the control node | Every single managed node |
| Latency per task | SSH handshake per batch | Persistent connection |

```d2
direction: right

cn: "Control node\nAnsible installed" {shape: rectangle}
lx: "Linux hosts" {shape: rectangle}
net: "Network devices\nCisco / Juniper" {shape: rectangle}
win: "Windows hosts" {shape: rectangle}
api: "Cloud APIs\nAWS / Azure / vSphere" {shape: rectangle}

cn -> lx: "SSH"
cn -> net: "SSH, or the device API"
cn -> win: "WinRM or SSH"
cn -> api: "HTTPS"
```

---

## Module Execution

Ansible transfers a Python script (or PowerShell for Windows) to the managed node, executes it, collects the JSON output, and removes it.

```mermaid
sequenceDiagram
    participant CN as Control Node
    participant MN as Managed Node
    CN->>MN: SSH connect
    CN->>MN: Transfer module (Python + args JSON)
    MN->>MN: Execute module
    MN-->>CN: Return JSON result {changed, rc, stdout}
    CN->>MN: Remove module temp files
    CN->>MN: SSH disconnect
```

---

## Roles

Roles provide a structured, reusable packaging format bundling tasks, handlers, variables, templates, and files.

![Ansible — How It Works — Diagram](../../../../assets/automation-ansible-architecture-how-it-works-diagram.svg)

---

## Collections

| Collection | Purpose |
|---|---|
| `ansible.builtin` | Core modules shipped with ansible-core |
| `community.general` | Broad community module library |
| `ansible.posix` | POSIX-specific modules |
| `community.vmware` | VMware vSphere automation |
| `amazon.aws` | AWS resource management |
| `azure.azcollection` | Azure resource management |
| `kubernetes.core` | Kubernetes / OpenShift automation |

---

## Execution Flow

```d2
direction: down

a: "ansible-playbook\nsite.yml" {shape: rectangle}
b: "Read the inventory\nand variables" {shape: rectangle}
c: "Start a play\nGather facts from its hosts" {shape: rectangle}
t: "Run the next task\non the hosts" {shape: rectangle}
g: "Did it change\nanything?" {shape: diamond}
n: "Notify the handler" {shape: rectangle}
m: "More\ntasks?" {shape: diamond}
h: "Run notified handlers\nonce each" {shape: rectangle}
p: "More\nplays?" {shape: diamond}
z: "Show the recap" {shape: rectangle}

a -> b
b -> c
c -> t
t -> g
g -> n: "Yes"
g -> m: "No"
n -> m
m -> t: "Yes"
m -> h: "No"
h -> p
p -> c: "Yes"
p -> z: "No"
```

---

## Ansible CLI vs AWX vs AAP

| Feature | Ansible CLI | AWX (open source) | AAP (Red Hat) |
|---|---|---|---|
| Interface | CLI only | Web UI + REST API | Web UI + REST API |
| RBAC | None | Yes | Yes — enterprise LDAP/SAML |
| Scheduling | External cron | Built-in scheduler | Built-in scheduler |
| Credential storage | Ansible Vault files | Encrypted database | Encrypted DB + EE isolation |
| Audit log | Local stdout/log | Activity stream | Activity stream + SIEM integration |
| Execution Environments | Via ansible-navigator | Yes (AWX 21+) | First-class EE support |
| Certified content | No | No | Red Hat certified collections |

---

## Execution Environments

Since Ansible Automation Platform 2.0, Ansible runs inside container images called Execution Environments (EEs). EEs bundle ansible-core, Python dependencies, and collection dependencies into an immutable image.

```bash
ansible-navigator run site.yml \
  --eei registry.redhat.io/ansible-automation-platform-25/ee-supported-rhel9:latest \
  --mode stdout

ansible-builder build \
  --file execution-environment.yml \
  --tag my-org/custom-ee:1.0
```


```text title="Expected output"
PLAY [all] *********************************************************************

TASK [Gathering Facts] *********************************************************
ok: [localhost]

TASK [Install packages] ********************************************************
changed: [localhost]

TASK [Configure services] ******************************************************
ok: [localhost]

PLAY RECAP *********************************************************************
localhost                  : ok=3    changed=1    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0

Running command:
  podman build -f context/Containerfile -t my-org/custom-ee:1.0 context
Complete! The build context can be found at: /path/to/context
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR! the role 'common' was not found on 'localhost'` | Verify the role exists in your roles/ directory or install it via ansible-galaxy install. |
    | `podman: command not found` | Install podman or docker and ensure it is in your PATH; ansible-builder requires a container runtime. |
    | EE file built with the wrong schema | ansible-builder 3.x needs `version: 3` in execution-environment.yml; without it the file is read as version 1 (see https://ansible.readthedocs.io/projects/builder/en/latest/definition/). |
---

## See also

- [Ansible — Design Standards](../design-standards/)
- [Ansible — Integrations](../integrations/)
- [Ansible — Deploy](../../deploy/)
