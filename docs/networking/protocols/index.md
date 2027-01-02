---
tags:
  - networking
description: "Networking and storage protocols in plain words: DNS, DHCP, NTP, TLS, LDAP, SMB, NFS, iSCSI, Fibre Channel, SNMP, syslog, email and APIs."
---
# Protocols

<div class="kb-summary">
How the basic protocols work, how to set them up safely, and how to find errors. If you don't know where to start, check DNS, time and certificates first. They cause a large part of all problems.
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="dns/"><strong>DNS</strong><span>Names, zones, forwarding and security.</span></a>
<a class="kb-card" href="dhcp/"><strong>DHCP</strong><span>Addresses, reservations, relay and failover.</span></a>
<a class="kb-card" href="ntp/"><strong>NTP</strong><span>The same time everywhere.</span></a>
<a class="kb-card" href="tls/"><strong>TLS</strong><span>Certificates, ciphers and expiry.</span></a>
<a class="kb-card" href="ldap/"><strong>LDAP</strong><span>Users and groups from a directory.</span></a>
<a class="kb-card" href="smb/"><strong>SMB</strong><span>Windows file shares and their rights.</span></a>
<a class="kb-card" href="nfs/"><strong>NFS</strong><span>File shares for Linux and VMware.</span></a>
<a class="kb-card" href="iscsi/"><strong>iSCSI</strong><span>Disks over the normal network.</span></a>
<a class="kb-card" href="fibre-channel/"><strong>Fibre Channel</strong><span>Disks over a network of their own.</span></a>
<a class="kb-card" href="snmp/"><strong>SNMP</strong><span>Read values from devices, and get alarms.</span></a>
<a class="kb-card" href="syslog/"><strong>Syslog</strong><span>Collect all logs in one place.</span></a>
<a class="kb-card" href="email-relay/"><strong>Email relay</strong><span>Alarms and scans by email.</span></a>
<a class="kb-card" href="api-connectivity/"><strong>API connectivity</strong><span>Test and use REST APIs.</span></a>
<a class="kb-card" href="service-integrations/"><strong>Service integrations</strong><span>Connect services with each other.</span></a>
</div>

## In one picture

```d2
direction: down

b: "Everything needs these" {
  dns: "DNS\nnames"
  ntp: "NTP\ntime"
  dhcp: "DHCP\naddresses"
}
s: "Security" {
  tls: "TLS\nencryption"
  ldap: "LDAP\nusers and groups"
}
d: "Storage" {
  f: "Files: SMB, NFS"
  k: "Disks: iSCSI, Fibre Channel"
}
o: "Operations" {
  snmp: "SNMP, syslog"
  mail: "Email, APIs"
}

b -> s
s -> d
s -> o
```

