---
tags:
  - dell
description: "Safe checks for Dell Secure Connect Gateway from an admin computer: web page, certificate, DNS and ports out to Dell."
---
# Secure Connect Gateway (SCG) — CLI Reference

<div class="kb-summary">
Safe checks you can run from an admin computer, and what to use instead of the old gateway commands.

*Applies to: Secure Connect Gateway 5.x (virtual edition)*
</div>

!!! danger "Don't use the gateway commands from old versions of this page"
    We couldn't find those commands, log folders or API addresses in Dell's guides, so they were removed. **Use the gateway's web page instead**, and ask Dell Support before you change anything from a command line.

```d2
direction: down
web: "1. Does the web page answer?"
crt: "2. Is its certificate right and in date?"
dns: "3. Can you look up Dell's servers?"
out: "4. Are 443 and 8443 open to Dell?"
in: "5. Is 9443 open from each system?"
web -> crt -> dns -> out -> in
```

## Quick Reference

| You want to | Use |
|---|---|
| See systems and their status | Web page: **Devices** |
| See details and the heartbeat | Web page: select the system |
| Collect data from a system | Web page: start a collection from **Devices** |
| Set up Policy Manager | Web page: **Settings > Environment configuration > Connectivity details** |
| Use an API | Dell has a REST API. **Take the addresses from Dell's guide**, not from old copies of this page |
| Check the web page, certificate and ports | The commands below |

## Check the Web Page and Certificate

These commands only read. Run them on an admin computer.

```bash
nc -vz <gateway> 5700

# Who issued the certificate, and when does it end?
openssl s_client -connect <gateway>:5700 -servername <gateway> </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -enddate
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

If the browser or a tool says the certificate isn't trusted, **don't skip the check**. Find out why with the gateway's owner.

## Check the Way Out to Dell

Run these from a computer on the **same network as the gateway**, with the same firewall rules. If you use a proxy, they don't test it.

```bash
for h in esrs3-core.emc.com esrs3-coredr.emc.com; do
  nslookup "$h"
  nc -vz "$h" 443
  nc -vz "$h" 8443
done
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

An open port proves only that the firewall lets you through. It **doesn't prove** that alerts reach Dell. Send a test alert from a storage system for that.

## Check the Way In

From the storage network, port 9443 on the gateway must be open:

```bash
nc -vz <gateway> 9443
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

See [Ports](../../cloudiq/architecture/ports.md) for the full list.

!!! note "Where these facts come from"
    Dell's *Secure Connect Gateway 5.x* guides (excerpts and a copy of the support matrix) and Dell's CloudIQ white paper (H15691). Screens change between versions, so check Dell's guide for yours. Nothing here was run on a real gateway.

## See also

- [Scripts](../scripts/index.md)
- [Operations](../operations/index.md)
- [Overview](../index.md)
