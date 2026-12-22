---
tags:
  - nutanix
  - networking
  - firewall
  - ports
  - ahv
  - prism
description: "Firewall ports for Nutanix AOS, AHV, Prism Central and disaster recovery, taken from the Nutanix ports and protocols list, with commands to test them."
---
# Nutanix — Ports and Network Requirements

<div class="kb-summary">
The ports to open for administrators, Prism Central, hosts, directory services and replication between sites, taken from Nutanix's own ports list.

*Applies to: AOS 7.x · AHV 10.x and 11.x*
</div>

---

## Before you begin

- **Don't put a firewall between the CVMs and hosts of one cluster.** They use many internal ports, and the list changes between releases. Nutanix keeps the internal list in [KB-1202](https://portal.nutanix.com/kb/1202).
- This page covers the common cases. Before you write firewall rules, export the full list for your products from [Ports and Protocols](https://portal.nutanix.com/page/documents/ports-and-protocols?productType=AOS).

```d2
direction: right

admin: "Administrators"
pc: "Prism Central"
ext: "DNS, NTP, directory,\nmail, syslog"
nut: "Nutanix support"
a: "Cluster at site A" {
  cvm: "CVMs"
  ahv: "AHV hosts"
  cvm <-> ahv: "all ports open"
}
b: "Cluster at site B" {
  cvm: "CVMs"
}

admin -> a.cvm: "9440, 22"
admin -> pc: "9440, 22"
pc <-> a.cvm: "9440"
a.cvm -> pc: "9300, 9301, 2123"
a.cvm -> ext: "53, 123, 389/636, 25, 514"
a.cvm -> nut: "8443 or 80, only for remote support"
a.cvm <-> b.cvm: "2009, 2020, 14119"
```

---

## Administrators

| Port | To | Purpose |
|---|---|---|
| 9440 TCP | CVMs, cluster virtual IP, Prism Central | Prism web console and API |
| 22 TCP | CVMs, AHV hosts, Prism Central | SSH |
| 2222 TCP | CVMs | Upload files to a container with SFTP |

---

## Prism Central and clusters

| Port | From → to | Purpose |
|---|---|---|
| 9440 TCP | Both directions, Prism Central and all CVMs plus the virtual IP | Management and API |
| 9300, 9301 TCP | Cluster → Prism Central | Secure channel between the two |
| 2123 TCP | Cluster → Prism Central | Needed from AOS 7.3 |
| 9361 TCP | Cluster → Prism Central | Incoming proxy connections |
| 2106 TCP | Prism Central → cluster | Life Cycle Manager |
| 2100 TCP | Cluster → Prism Central | Only while you deploy Prism Central. You can close it afterwards |
| 2121 TCP | Prism Central and CVMs → CVMs | Only before AOS 7.5 |
| 3260, 3205 TCP | Prism Central → data services IP and CVMs | Storage volumes used by Prism Central |

---

## AHV hosts

| Port | From → to | Purpose |
|---|---|---|
| 49152–49215 TCP | AHV ↔ AHV | Live migration data |
| 16514 TCP | AHV ↔ AHV | Migration control, with TLS |
| 22 TCP | AHV ↔ AHV | SSH |
| 6081 UDP | AHV ↔ AHV | Overlay networks (VPCs) |
| 7030 TCP | CVMs and Prism Central → AHV | AHV gateway |
| 9446 TCP | AHV → Prism Central | Statistics |
| 6653 TCP, 6652 TCP | Prism Central → AHV, AHV → Prism Central | Network controller |

---

## Services the cluster uses

| Port | To | Purpose |
|---|---|---|
| 53 TCP/UDP | DNS servers | Name resolution |
| 123 UDP | NTP servers | Time. Hosts need it as well |
| 389 TCP | Domain controllers | LDAP without encryption |
| **636 TCP** | Domain controllers | LDAPS, one domain. Use this one |
| 3268 TCP | Domain controllers | Global catalog without encryption |
| **3269 TCP** | Domain controllers | Global catalog with TLS, for several domains in one forest |
| 25 TCP | Mail server | Alert email. Use the port your server needs |
| 514 TCP/UDP | Syslog server | Logs. The port can be changed |
| 162 TCP/UDP | Monitoring server | SNMP traps |
| 161 TCP/UDP | From the monitoring server to CVMs | SNMP queries (SNMP v3 only) |
| 5696 TCP | Key management server | External keys for encryption |
| 443 TCP, 80 TCP | vCenter Server | ESXi clusters only |
| 8443 TCP, 80 TCP | `nsc01.nutanix.net`, `nsc02.nutanix.net` | Remote support tunnel. Used only while you turn it on |

Life Cycle Manager and Pulse need internet access too. Their addresses are in the same Nutanix list under the product **LCM** and **Pulse**.

---

## Clients that use Nutanix Volumes (iSCSI)

| Port | To | Purpose |
|---|---|---|
| 3260 TCP | Data services IP **and** every CVM | First connection |
| 3205 TCP | Data services IP **and** every CVM | The data connection after the redirect |
| 8009, 4420 TCP | The cluster | Only for volumes over NVMe/TCP |

Open both iSCSI ports. Clients connect to the data services IP first and are then sent to one of the CVMs. Always give clients the data services IP, never a CVM address.

Nutanix Files and Objects have their own servers and port lists. Choose the product in [Ports and Protocols](https://portal.nutanix.com/page/documents/ports-and-protocols?productType=AOS).

---

## Replication between sites

| Port | Between | Purpose |
|---|---|---|
| 2009 TCP | CVMs ↔ remote CVMs | Stargate, the replicated data |
| 2020 TCP | CVMs ↔ remote CVMs | Cerebro, replication control |
| 14119 TCP | CVMs ↔ remote CVMs | Cerebro, encrypted |
| 9440 TCP | Prism Central and CVMs at both sites | Management |
| 2030, 2036, 2073, 2090 TCP | CVMs ↔ remote CVMs | Synchronous replication and live migration between clusters |

For synchronous replication you must also open the ports in the CVMs' own firewall, on both sites:

```bash
allssh 'modify_firewall -f -r <remote_cvm_ip>,<remote_virtual_ip> -p 2030,2036,2073,2090 -i eth0'
```

Replace the addresses with **all** CVM addresses of the other site plus its virtual IP, separated by commas. Follow the [disaster recovery port list](https://portal.nutanix.com/page/documents/ports-and-protocols) for your release, because it differs when you use a separate replication network.

---

## Verify

```bash
# From an admin computer: is Prism reachable, and is its certificate trusted?
curl -sS -o /dev/null -w "%{http_code}\n" https://<prism-name>:9440/

# From a CVM: replication ports to the other site
nc -zv <remote-cvm-ip> 2009
nc -zv <remote-cvm-ip> 2020

# From a CVM: directory over TLS
nc -zv <domain-controller> 636

# From a CVM: are DNS and NTP set, and is time in sync?
ncli cluster get-name-servers
ncli cluster get-ntp-servers
ncc health_checks run_all
```

If `curl` reports a certificate problem, don't skip the check. Install a certificate from your own authority on Prism, or add that authority's certificate with `--cacert <file>`.

---

## Sources

- [Nutanix ports: AOS](https://portal.nutanix.com/page/documents/ports-and-protocols?productType=AOS)
- [Nutanix ports: AHV](https://portal.nutanix.com/page/documents/ports-and-protocols?productType=AHV)

## See also

- [Nutanix — How It Works](../how-it-works/)
- [Nutanix — Design Standards](../design-standards/)
- [Nutanix — Troubleshooting](../../troubleshooting/)
