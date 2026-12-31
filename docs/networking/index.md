---
tags:
  - networking
description: "Networking pages: find a connection problem, switches and routes, firewalls, load balancers, and protocols such as DNS and TLS."
---
# Networking

<div class="kb-summary">
Find a connection problem, or look up how a part of the network works.

*Applies to: Networks with Cisco switches, Linux and Windows hosts*
</div>

## What do you need?

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="troubleshooting/">
  <strong>No connection</strong>
  <span>Find out where the way stops.</span>
</a>

<a class="kb-card" href="troubleshooting/dns-resolution/">
  <strong>A name isn't found</strong>
  <span>DNS problems, step by step.</span>
</a>

<a class="kb-card" href="protocols/">
  <strong>Protocols</strong>
  <span>DNS, DHCP, TLS, LDAP, NFS, SMB and more.</span>
</a>

</div>

## All sections

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="switching-routing/">
  <strong>Switching & Routing</strong>
  <span>VLANs, trunks, routes, OSPF and BGP.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Network Security</strong>
  <span>Firewalls, VPN and rules.</span>
</a>

<a class="kb-card" href="services/">
  <strong>Load Balancer & Services</strong>
  <span>Load balancers and address management.</span>
</a>

<a class="kb-card" href="network-design/">
  <strong>Network Design</strong>
  <span>Zones, redundancy and VLAN plan.</span>
</a>

<a class="kb-card" href="external-connectivity/">
  <strong>External Connectivity</strong>
  <span>Internet, WAN, cloud and partners.</span>
</a>

</div>

## Where does it stop?

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Own address and\ngateway: ping"
b: "Target address: ping"
c: "Name: dig, nslookup"
d: "Port: nc,\nTest-NetConnection"
e: "App or certificate"
a -> b: "works"
b -> c: "works"
c -> d: "works"
d -> e: "works"
```

The first step that fails shows you where to look. **A failed ping alone proves nothing:** many firewalls block ping but let the app through.
