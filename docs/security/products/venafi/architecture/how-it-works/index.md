---
tags:
  - architecture
  - security
description: "How Venafi manages certificates: servers, database, policy folders, CA templates, the way of a certificate, and what happens if a server fails."
---
# Venafi — How It Works

<div class="kb-summary">
How Venafi gets, installs and watches certificates.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: down
u: "People, vcert, API"
l: "Load balancer"
v: "Venafi servers"
d: "SQL Server\nwith all data"
c: "CA"
t: "Servers and\nload balancers"
u -> l: "HTTPS"
l -> v
v -> d
v -> c: "gets certificates"
v -> t: "installs them"
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

You only need to know what a certificate is: a file that proves the name of a server, for a limited time. If it ends, connections fail. With hundreds of them, nobody can watch this by hand.

## The Parts

| Part | What it does |
|---|---|
| **Main service** (*vPlatform*) | Does the work: asks CAs, installs, checks, renews |
| **Website** (IIS) | The web pages and the API |
| **Logging** | Writes events, and sends emails and syslog |
| **SQL Server** | Keeps everything: settings, certificates and encrypted private keys |
| **Encryption key** | Protects the secrets in the database. It's **not** in the database |
| Server Agent | Optional program on other servers |

All Venafi servers are the same kind, and share one database. There's no main server and no spare server. You can decide which server does which work.

## Policy Folders

Certificates are in folders, like files. The start is `\VED\Policy`.

- A folder sets rules: CA, key size, contact, approver, renewal
- Rules and rights go down to the folders below
- A **locked** rule can't be changed further down

More: [Access control](../../security/access-control/index.md#rules-on-folders).

## The Way of a Certificate

```d2
direction: down
r: "Request"
p: "Does it follow\nthe rules?" {shape: diamond}
x: "Refused"
a: "Approval,\nif needed"
c: "CA makes the\ncertificate"
i: "Install it"
w: "Check it\neach day"
n: "Renew before\nthe end"
r -> p
p -> x: "no"
p -> a: "yes"
a -> c -> i -> w -> n
n -> a
```

1. Someone asks for a certificate, or Venafi finds an old one in the network.
2. Venafi checks the rules of the folder.
3. A **CA template** tells it how to reach the CA.
4. It gets the certificate, and stores it.
5. With the type *Provisioning*, it installs it too. See [the types](../../operations/procedures/index.md#choose-the-management-type).
6. Once a day, it checks if the real server shows the right certificate.
7. By default, it renews 30 days before the end. **A renewed certificate is a new one**, and must be installed again.

Each step has a [number](../../troubleshooting/known-issues.md#stages) that you see if there's an error.

## What Happens If Something Fails?

| What fails | What happens |
|---|---|
| All of Venafi | Your certificates still work **until they end**. Nothing is renewed |
| One of two servers | The other one goes on, if it can reach the same CAs and networks |
| The database | Venafi stops completely |
| The CA | New requests wait or fail |
| The encryption key is lost | **The private keys and passwords in the database are lost** |

## Several Networks

Give each closed network its own Venafi server, and set that this server does the work there. It needs a way to the database. Then the other servers don't need access. Keep the way to the database fast: with a slow one, everything is slow.

## The Cloud Service

There's also *Certificate Manager, SaaS*. The vendor runs it, and you install a small helper in your network. It works differently, so these pages don't fit it.

## See also

- [Ports](../ports.md)
- [Integrations](../integrations/index.md)
- [Vendor: policies](https://docs.venafi.com/Docs/current/TopNav/Content/Policies/c_policies_tpp.php)
- [Vendor: stages](https://docs.venafi.com/Docs/current/TopNav/Content/Certificates/r-cert-lifecycle-stages.php)
- [Vendor: network needs](https://docs.venafi.com/Docs/current/TopNav/Content/Install/r-network-connectivity-requirements.php)
