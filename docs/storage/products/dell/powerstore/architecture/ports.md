---
tags:
  - powerstore
  - dell
  - networking
  - firewall
  - ports
  - storage
description: "How to plan and check PowerStore firewall rules without opening too much or cutting off recovery."
---
# Dell PowerStore — Ports and Network Requirements

<div class="kb-summary">
How to plan and check PowerStore firewall rules without opening too much or cutting off recovery.

*Applies to: PowerStore T, Q and X models. Features depend on the model and version.*
</div>

```d2
direction: down

s1: "List every connection" {shape: rectangle}
s2: "Get the official ports for your version" {shape: rectangle}
s3: "Check source, target and direction" {shape: rectangle}
s4: "Add and test new rules" {shape: rectangle}
s5: "Check old rules before removing them" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

Product details come from Dell's **5.x CLI guides**, the **4.3.0.0 release notes** and the
[PowerStoreOS matrix](https://www.dell.com/support/kbdoc/en-us/000175213). Get the guides for your model and version from the
[Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). The rest is general safety advice. Nothing here was run on a real array.

!!! warning "Don't use port lists or support addresses from old pages"
    They weren't checked for your setup. Find out what uses a rule **before you remove
    it**. Removing one could stop management, replication, backups or recovery. **Don't use
    the old mediator port, 6666.** Dell's CLI guide uses the name `witness`.

The **Security Configuration Guide** for your version is the place to look for the full
port list. If it doesn't cover a connection, ask Dell Support.

## Checked Defaults

| Port | Use | Source |
|---|---|---|
| **TCP 443** | Default port for `pstcli` to manage the array | CLI User Guide 5.x |
| **5696** | Default port for outside key servers (**KMIP**) | CLI Reference 5.x |

**This isn't a full firewall list.** These ports can be changed, so check your settings.

## List Every Connection

| Area | What to check |
|---|---|
| **Management** | Admin computers, `pstcli`, APIs, VMware, backup and monitoring |
| **Core services** | DNS, time, email, logs, sign-in and certificates |
| **Block storage** | Each host and storage address, for the protocol you use |
| **File storage** | Each NAS address and client, plus Active Directory, LDAP, Kerberos and other services |
| **Replication and Metro** | Management and data traffic in **both directions**, plus the witness |
| **Encryption keys** | Every appliance and key server, **including during a restart or site failure** |
| **Import** | The source array, PowerStore and hosts |
| **Dell Support** | The approved method and current addresses for your version |

Fibre Channel doesn't use IP firewall rules, but you still need the right **zoning**.

## Change Rules Safely

1. Match the **exact source, target, port, protocol and direction** with Dell's guide.
2. Save the current rules. Get approval at every site, and have a separate way back in.
3. Make sure no failover, test, import, upgrade or recovery is running.
4. Add only the new access you need, then test it. Find out what uses each old rule before
   you remove it.
5. If anything unexpected fails, stop and follow your rollback plan.

## Verify

- Test from the **system that uses the connection**. An open port doesn't prove that
  sign-in, certificates or the return path work
- Every host, admin, backup, replication, witness and key connection works
- Systems that shouldn't connect **can't**
- Certificate checks stay on, and the rule records are up to date

---


---

## See also

- [Dell PowerStore — Architecture](../how-it-works/)
- [Dell PowerStore — Deploy](../../deploy/)
- [Dell PowerStore — Operations](../../operations/)
