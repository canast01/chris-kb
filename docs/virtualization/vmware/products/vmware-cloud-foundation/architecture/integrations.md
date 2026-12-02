---
tags:
  - architecture
  - vcf
  - vmware
---
# VMware Cloud Foundation — Integrations

*Applies to: VMware vSphere 7.x / 8.x*
![VMware Cloud Foundation — Integrations](../../../../../assets/virtualization-vmware-vmware-cloud-foundation-architecture-i.svg)

```bash
ldapsearch -H ldaps://<dc-ip>:636 -x -D "<bind-account-dn>" -W \
  -b "dc=domain,dc=com" "(sAMAccountName=<test-user>)"
```
```text
SDDC Manager → Administration → Backup → Configure
→ Set SFTP target → schedule daily → retain 7+ restore points
```
```text
SDDC Manager → Administration → Syslog → Add Syslog Server
→ Protocol: TLS (recommended) or UDP/TCP → Port: 6514 or 514
```

!!! danger "Command that changed every host in a cluster removed"
    The old command replaced each host's log target with **one UDP server**, then restarted logging on **every host in a cluster**. It didn't save the old targets or check that logs arrived. **If a change may have started, contact the logging and security teams straight away.** Check that recent test events from **every affected host** reach each approved log server. Don't delete local logs, restart logging again or send another list of servers. **If logs may have been lost or gone to the wrong place, or an attack may be involved, let the security team lead.** Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. The safety steps are general guidance, not a vendor procedure.

**To change where hosts send their logs:**

1. Save each host's current log targets in approved storage. **A new value may replace every existing target**, including security log servers.
2. Get the complete approved list from the logging and security teams, including the protocol and port. Check that the firewall allows it. Ask whether UDP is acceptable, because it can drop logs without warning.
3. Get approval. Change **one host**, using vCenter or Broadcom's guide for your version.
4. Send a test event, and check that it reaches **every** approved log server. Check that security alerts still work.
5. If anything fails or isn't clear, stop and get help. Change the next host only after the last one has passed.


## See also

- [VMware Cloud Foundation — How It Works](../how-it-works/)
- [VMware Cloud Foundation — Deploy](../../deploy/)
