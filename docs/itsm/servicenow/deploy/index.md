---
tags:
  - servicenow
  - deployment
description: "Set up a ServiceNow instance: basics, SSO, users and groups from the directory, MID Server on Linux and Windows, email, processes, tests and go-live."
---
# ServiceNow — Initial Instance Setup

<div class="kb-summary">
Set up a new instance in an order that saves work later: basics, sign-in, people, MID Server, email, and only then the processes.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

b: "Basics"
s: "Sign-in\nwith SSO"
u: "Users and\ngroups"
m: "MID Server"
e: "Email"
p: "Processes"
g: "Go-live"

b -> s -> u -> m -> e -> p -> g
```

## Before you begin

- **Instances:** you get them from ServiceNow under your contract, usually development, test and production. For learning, there's a free personal instance at [developer.servicenow.com](https://developer.servicenow.com/). It's not for real data, and it's deleted if you don't use it.
- **Set up everything in development** and move it with update sets.
- **Decided beforehand:** who runs the platform, which processes start first, which priorities and target times apply.
- **Prepared:** contact for the identity provider, address for incoming mail, server for the MID Server.

## 1. Basics

1. Sign in as `admin`, change the password, and put it in the vault. It becomes one of the [emergency accounts](../security/authentication/index.md#local-accounts).
2. Your own account with your name and the role `admin`. From now on, work only with it.
3. **System Properties** → **Basic Configuration**: company name, logo, time zone, date format.
4. **Different colors** for development, test and production. This prevents many mistakes.
5. Create an update set. Everything after this goes into it.

## 2. Sign-in

[Single sign-on](../security/authentication/index.md#single-sign-on) first. Then nobody gets a local password that you have to remove later.

## 3. Users and groups

Best with SCIM directly from the identity provider. With LDAP:

1. **System LDAP** → **Create New Server**. Address with `ldaps://…:636`, an account that can only read, and the MID Server from step 4.
2. *Starting search directory* as narrow as possible, and a filter. In Active Directory for active people, for example:

    ```text
    (&(objectCategory=person)(objectClass=user)(!(userAccountControl:1.2.840.113556.1.4.803:=2)))
    ```

3. **Browse**: are they the right ones? Service accounts and test users don't belong here.
4. Check the *transform map*. It must recognize people by a value that never changes.
5. First load ten people, look at them, then everybody.

**People who left** disappear from this filter, and stay active in ServiceNow. Decide how they'll be deactivated, for example with a job that compares both lists.

Give groups the roles, not the people: [Access Control](../security/access-control/index.md).

## 4. MID Server

A server of its own with at least 4 cores. Windows if you want to reach Windows servers. Firewall as described in [Ports](../architecture/ports.md).

1. Create a user for it in ServiceNow with the role `mid_server`. One account for each MID Server.
2. **MID Server** → **Downloads**: package for your system, and the signature with it.

=== "Linux"

    ```bash
    # Check the signature first. The .pem and .bin are in the signature ZIP
    openssl dgst -sha256 -verify <key>.pem -signature <signature>.bin <package>.rpm     # Verified OK
    sudo useradd --system --create-home --shell /usr/sbin/nologin svc_mid
    sudo rpm -ivh <package>.rpm                    # Ubuntu, Debian: sudo dpkg -i <package>.deb
    cd /opt/servicenow/mid/agent
    sudo ./installer.sh                            # asks for address, user, password, name
    ```

    At *run_as_user*, enter `svc_mid`, not `root`. There's also a silent installation, but with it the password is visible in the command.

=== "Windows"

    1. Turn on *File and Printer Sharing* for the installation.
    2. Start the MSI as administrator. Enter the address, user, password and name.
    3. Run the service with a domain account that has administrator rights **on the targets**. It must not be a domain administrator.

3. **MID Server** → **Servers**: status is *Up*.
4. Open it → **Validate**. Choose only the applications and IP ranges that it needs.
5. After a few minutes, *Validated* is *Yes*.

Is it stuck at *Validating* or *Down*? See [Common Issues](../troubleshooting/common-issues/index.md).

## 5. Email

1. ServiceNow's own mail server sends from the start. To send from your own domain, enter ServiceNow in SPF, and set up DKIM and DMARC. Otherwise messages land in spam.
2. Incoming: forward your address, such as `help@example.com`, to the address of the instance.
3. **On development and test: turn off sending**, or redirect everything to one address.

## 6. Processes

Incidents first. Then requests, changes, and only after that problems and the CMDB. Each one:

- [ ] Categories: at most ten, and words that users understand
- [ ] Groups and rules for assignment
- [ ] Priorities and target times
- [ ] Notifications: few. If there are too many, nobody reads them
- [ ] Tried by people who'll work with it

Change as little as possible. See [the rules for changing the platform](../architecture/design-standards/index.md#changing-the-platform).

## Verify

Before going live, on production:

- [ ] Sign-in with SSO, as a normal user and as an agent
- [ ] Emergency account works
- [ ] A user reports an incident in the portal, it reaches the right group, and the answer comes back by mail
- [ ] A person without a role sees only their own tickets
- [ ] MID Server *Up* and *Validated*
- [ ] *Security Center* shows nothing critical
- [ ] Test records deleted, and the default test users locked
- [ ] Somebody checks the instance each day: [Health Checks](../operations/health-checks/index.md)

## Sources

- [Install a MID Server on Linux](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/t_InstallAMIDServerOnLinux.html)
- [Install a MID Server on Windows](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/mid-server-install-prereqs.html)
- [Validate a MID Server](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/t_ValidateAMIDServer.html)
- [Define an LDAP server](https://www.servicenow.com/docs/r/platform-security/ldap-integration/t_DefineAnLDAPServer.html)

## See also

- [ServiceNow — How It Works](../architecture/how-it-works/index.md)
- [ServiceNow — Security](../security/index.md)
