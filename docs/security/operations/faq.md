---
tags:
  - security
  - siem
  - faq
description: "Short answers about log retention, new log sources, too many alerts, slow searches and backup of rules in a SIEM."
---
# Security Operations — Frequently Asked Questions

<div class="kb-summary">
Short answers about logs, alerts and the SIEM, the system that collects and searches them.

*Applies to: Any SIEM, such as Splunk, Microsoft Sentinel or Graylog*
</div>

## Logs

**Q: How long should we keep logs?**

As long as your rules say. PCI DSS, for example, asks for **12 months**, with the last 3 months ready to search. GDPR gives no number: keep personal data only as long as you need it. Ask your data protection contact, then write it down. See [Log Retention](log-retention/index.md).

**Q: Which logs do we need first?**

Sign-ins (Active Directory, VPN, cloud), changes to admin rights, firewalls, and the backup system. Start with these four, and do them well.

**Q: How do I add a new source?**

1. Ask what the logs are for. A log that nobody uses only costs money
2. Send it encrypted, if the source can do that
3. Check that time, computer name and user are read correctly
4. Do something on the source that must show up, such as a failed sign-in, and look for it
5. **Create an alarm for silence:** no log from this source for some hours

**Q: How do I notice that a source has stopped?**

Only with an alarm for it. A quiet source looks the same as a healthy one. This is the most common gap.

## Alerts

**Q: There are ten times more alerts since last night. What now?**

Don't switch anything off yet.

1. Is it **one rule** or many? One user, or one computer?
2. What changed yesterday: a new rule, a new system, an update?
3. Can't you explain it? Treat it as a real incident: [Incident handling](../incident-handling/index.md)
4. If it's a false alarm, make the rule more exact. Write down why, and who agreed

**Q: May I switch off a rule that's always wrong?**

Repair it first. If you have to switch it off, set an end date and tell the team. Otherwise nobody remembers it.

**Q: What does UEBA mean?**

*User and entity behavior analytics.* The system learns what's normal for a person or computer, and reports what's unusual. It needs some weeks to learn. It doesn't replace fixed rules.

## Running It

**Q: Searches are very slow. Where do I start?**

Shorten the time range first. Then search in fields instead of the whole text, and don't begin a word with `*`. Look for dashboards that repeat a big search every minute.

**Q: How do I update the SIEM without losing logs?**

Follow the maker's order. Before you start, check whether the senders keep their logs while the SIEM is down, and for how long. Plain syslog over UDP keeps nothing. Afterwards, look for a gap in the time.

**Q: What do I back up?**

Rules, dashboards, saved searches and user roles. Best keep them as files in Git, so that you can also see who changed what. The logs need their own protected copy. **Copies inside the SIEM cluster aren't a backup:** if somebody deletes data, it's gone in all of them.

**Q: Can I get back one deleted rule?**

Yes, if you have it in Git or in an export. Without one, you may have to restore the whole system. So export the rules before every change.

## See also

- [Event Correlation](event-correlation/index.md)
- [Security runbooks](runbooks/index.md)
- [Security operations](index.md)
