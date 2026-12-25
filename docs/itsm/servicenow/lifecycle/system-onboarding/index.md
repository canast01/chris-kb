---
tags:
  - servicenow
  - lifecycle
description: "Onboard a new server: base settings, safe SSH and firewall changes, monitoring, logs, backup with a restore test, CMDB entry and handover."
---
# System Onboarding Procedure

<div class="kb-summary">
A new server is only ready when it is secured, monitored, backed up and recorded. Until then, no production data goes on it.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

b: "Base:\nname, time, updates"
s: "Secure"
m: "Monitoring\nand logs"
k: "Backup and\nrestore test"
c: "CMDB"
h: "Handover"

b -> s -> m -> k -> c -> h
```

First check whether everything is prepared: [Environment Readiness](../environment-readiness/index.md).

## 1. Base

```bash
hostnamectl                              # name
timedatectl                              # time zone, "System clock synchronized: yes"
dig +short "$(hostname -f)"              # own name in DNS
sudo dnf upgrade --refresh               # Debian and Ubuntu: apt update && apt upgrade
```

Then restart once and see whether everything comes back. This is the best time for it.

## 2. Secure

!!! danger "Commands that could lock people out removed"
    The old block made security, service, SSH and firewall changes all at once. It turned off SSH password sign-ins and limited who could use SSH, **without first testing an allowed key**. It also changed the firewall's default to `drop` before adding SSH access. **If someone used it, keep every working session open, even if sign-ins still work.** Contact the server and security teams, and check approved console access. From a **separate** session, test an allowed account, emergency access and important services. **Don't restart SSH or the system, turn off the firewall, or keep changing settings.** Keep the logs. If people or services have lost access, treat it as an outage. This is general safety guidance. It wasn't checked against a vendor guide.

Look at the present state. These commands change nothing:

```bash
sudo sshd -t                             # no output = no errors
sudo sshd -T | grep -Ei 'permitrootlogin|passwordauthentication|allowgroups'
sudo firewall-cmd --get-active-zones && sudo firewall-cmd --list-all     # RHEL
sudo ufw status verbose                                                  # Ubuntu
getenforce                                                               # RHEL: Enforcing
ss -tlnp                                 # what's listening? Explain each line
```

**To make SSH safer without locking people out:**

1. List everyone and everything that signs in, including automation, backups and emergency accounts. Keep the security requirements, and have a tested plan for undoing the change.
2. Keep a session open and test approved console access. **Change sign-in settings and firewall rules separately.**
3. Set up and test each approved key and group from a **separate** session, with existing access still working.
4. Get approval and change one test server first. Check the settings before you reload SSH. **Settings with no errors can still lock people out.**
5. After the change, open **new** sessions for each allowed account. Make sure blocked accounts can't sign in. Test automation, backups and emergency access before changing another server.
6. If anything fails, keep the working session open and use only the tested plan. **Don't leave weaker security in place without the security team's approval.**

**To change a firewall safely:**

1. List every needed connection with its owner. Include admin access, DNS, time, monitoring, backups and apps. Check IPv4 **and** IPv6.
2. Check which zone or profile each network connection uses, and find every existing rule. Save the settings.
3. Keep a session open, and test approved console access and the plan for undoing the change.
4. Get approval. On a test server, add the exact access rules **before** you block anything. Check that the rules are active, and test them from a **new** session.
5. Make the block rule a separate, approved change. Test access that should work **and** access that should be blocked. **Don't open SSH or remote desktop to every network.**
6. If anything is wrong, stop and use only the tested plan. Check that the rules are still right after the next approved restart.

**Test security settings, SELinux and each service separately.** Check every owner and everything that uses them before turning off a service.

**Administrator accounts:** put the password of the local account in the vault (for example CyberArk) and let the vault change it.

## 3. Monitoring and logs

- Install the agent from your own package source, not with a script from the internet.
- The port of the agent, such as 9100 for `node_exporter`, may only be reachable from the monitoring server.
- Test an **alert**, not only whether data arrives: stop a harmless service. Does the right person get the message?

Logs with `rsyslog`, over TCP and with a queue, so that nothing is lost if the central server is down for a while:

```text
# /etc/rsyslog.d/90-central.conf
*.* action(type="omfwd" target="syslog.example.com" port="514" protocol="tcp"
           queue.type="LinkedList" queue.filename="central" queue.maxDiskSpace="1g"
           queue.saveOnShutdown="on" action.resumeRetryCount="-1")
```

```bash
sudo rsyslogd -N1                        # check the file
sudo systemctl restart rsyslog
logger "test from $(hostname -f)"        # does it arrive at the central server?
```

This sends without encryption. If the logs contain sensitive data or leave your network, use TLS.

## 4. Backup

1. Add the server to the backup job, or give it the tag from which the job is built.
2. Run the job once.
3. **Restore one file and compare it.** For a database, restore the database to another place.
4. Write the duration down. That's your real RTO.

## 5. Record it

In ServiceNow, best through Discovery and not by hand: name, serial number or VM ID, system, place, environment, **both owners**, support group, update group, protection level, end date. Relationships: what runs on it, what does it need?

Also in the inventory of your automation, for example Ansible, and test it:

```bash
ansible <host> -i inventory/production -m ansible.builtin.ping
```

## 6. Handover

- [ ] Name, time, updates, one restart tested
- [ ] SSH and firewall tested from a **separate** session
- [ ] Vulnerability scan without critical results
- [ ] Alert arrived at the right person
- [ ] Logs arrive
- [ ] Restore tested, duration known
- [ ] CMDB complete, with relationships
- [ ] Team knows how to start, stop and reach somebody
- [ ] Temporary accounts and rules are gone

## Sources

- [rsyslog: reliable forwarding](https://docs.rsyslog.com/doc/tutorials/reliable_forwarding.html)
- [Identification rules](https://www.servicenow.com/docs/r/servicenow-platform/configuration-management-database-cmdb/c_IdentificationRules.html)

## See also

- [Environment Readiness Checklist](../environment-readiness/index.md)
- [CMDB Data Quality and Management](../../asset-inventory/cmdb/index.md)
