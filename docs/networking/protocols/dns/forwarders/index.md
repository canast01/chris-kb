---
tags:
  - networking
description: "DNS forwarders on Windows and BIND: global and conditional forwarders, root hints, split DNS, forwarding loops, and the mistakes that cause slow answers."
---
# DNS Forwarders

<div class="kb-summary">
A forwarder is the server that your DNS server asks for names it doesn't know. A conditional forwarder does this for one domain only.

*Applies to: Windows Server 2019 to 2025 with the DNS Server role · BIND 9*
</div>

---

## Who gets asked?

```d2
direction: down

q: "Query from a client"
z: "Do I have the zone,\nor is it in the cache?" {shape: diamond}
a: "Answer it"
c: "Is there a conditional\nforwarder for the domain?" {shape: diamond}
p: "Ask the partner's\nor cloud's DNS server"
f: "Ask the global forwarder"
r: "No reply: use the root hints,\nif that's allowed"

q -> z
z -> a: "Yes"
z -> c: "No"
c -> p: "Yes"
c -> f: "No"
f -> r
```

---

## Global forwarders

```powershell
Get-DnsServerForwarder

# This REPLACES the whole list. Use at least two servers
Set-DnsServerForwarder -IPAddress 192.0.2.1, 192.0.2.2 -UseRootHint $true

# Test each one before you add it
Resolve-DnsName www.example.com -Server 192.0.2.1 -DnsOnly
```

| Setting | Good for | Think about |
|---|---|---|
| Forwarders, with root hints as reserve | Most networks | The server must reach the internet on port 53 |
| Forwarders only (`-UseRootHint $false`) | Networks where all DNS must go through a filter | If all forwarders fail, no outside names work |
| Root hints only | A resolver that shouldn't depend on others | Same firewall rule, and slower at first |

If your forwarder blocks malicious sites, root hints are a way around it. Then turn them off, and use enough forwarders.

---

## Conditional forwarders

```powershell
# Stored on this server only
Add-DnsServerConditionalForwarderZone -Name "partner.example.net" -MasterServers 198.51.100.53, 198.51.100.54

# Stored in Active Directory, so all DNS servers in the forest get it
Add-DnsServerConditionalForwarderZone -Name "cloud.example.net" -MasterServers 10.20.0.4 -ReplicationScope Forest

Get-DnsServerZone | Where-Object ZoneType -eq "Forwarder"
```

For a forwarder on this server only, **leave out** `-ReplicationScope`. The value `None` doesn't exist.

```text
# BIND 9, in named.conf
zone "partner.example.net" {
    type forward;
    forward only;
    forwarders { 198.51.100.53; 198.51.100.54; };
};
```

**Azure:** `168.63.129.16` only answers from inside Azure. From your own network, forward to an Azure DNS Private Resolver or a DNS server in Azure. Forward the **public** name of the service, such as `blob.core.windows.net`, not the `privatelink` name.

---

## Split DNS

The same domain has other addresses inside than outside. Your internal server then owns the zone, so it **never asks the outside** for names in it.

The usual problem: someone adds a new public name, and it works everywhere except in your own network. Add it to the internal zone too, or give only single names an internal zone, such as `app.example.com`.

---

## Loops and slow answers

| Problem | Cause | Solution |
|---|---|---|
| `SERVFAIL` or long waits for unknown names | Server A forwards to B, and B back to A | Draw the way on paper. All must lead out in one direction |
| First lookup slow, then fast | The first forwarder doesn't answer, so the server waits for the next | Test each one, and remove dead ones |
| Works on one DNS server only | The conditional forwarder is stored on that server only | Store it in Active Directory, or add it everywhere |
| Only some domains fail | DNSSEC, or a firewall that blocks TCP 53 or large UDP answers | `dig +tcp`, then `dig +cd`. If the second works, DNSSEC is the reason |

---

## Sources

- Microsoft: [Set-DnsServerForwarder](https://learn.microsoft.com/powershell/module/dnsserver/set-dnsserverforwarder) and [Add-DnsServerConditionalForwarderZone](https://learn.microsoft.com/powershell/module/dnsserver/add-dnsserverconditionalforwarderzone)
- Microsoft: [private endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns-integration)
- [BIND 9 manual](https://bind9.readthedocs.io/en/stable/)

## See also

- [Zones](../zones/index.md)
- [Troubleshooting](../troubleshooting/index.md)
