---
tags:
  - linux
description: "Join a Linux server to Active Directory or LDAP, limit who can log in, and fix login problems."
---
# Linux — Directory Integration (Active Directory and LDAP)

<div class="kb-summary">
Let people log in to Linux with their company account, and find out why it fails.

*Applies to: RHEL and Rocky 9, Ubuntu and Debian, SSSD*
</div>

```d2
direction: down

u: "User logs in"
s: "SSSD on the server"
c: "Local cache"
a: "Active Directory\nor LDAP"
p: "Is the user's group\nallowed here?" {shape: diamond}
y: "Logged in"
n: "Refused"

u -> s
s -> a: check the password
a -> c: keep a copy
s -> p
p -> y: yes
p -> n: no
```

## Which method?

| You want | Use |
|---|---|
| Log in to Linux with an AD account | **SSSD**, with `realm join` |
| A Samba file server for Windows users | **Winbind**. Red Hat [doesn't support SSSD](https://docs.redhat.com/en/documentation/Red_Hat_Enterprise_Linux/10/html/configuring_and_using_network_file_services/using-samba-as-a-server) for this |
| Log in with an LDAP server that isn't AD | SSSD with `id_provider = ldap` |

Choose **one** method for each server.

## Join Active Directory with SSSD

**Before you start:** the server must use the DNS servers of the domain, and its clock must be right. Keep a second session open as root, so you can't lock yourself out.

```bash
# RHEL, Rocky
dnf install -y realmd sssd sssd-tools adcli oddjob oddjob-mkhomedir samba-common-tools krb5-workstation

# Ubuntu, Debian
apt-get install -y realmd sssd sssd-tools adcli samba-common-bin krb5-user
```

```bash
# Can the server find the domain?
realm discover corp.example.com

# Join. It asks for the password
realm join -U <join-account> corp.example.com

# Check
realm list
id someone@corp.example.com
```

Use an account that may only join computers. You don't need a domain admin.

## Limit who can log in

Do this **right after the join**. Red Hat recommends that [nobody has access until you allow them](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/integrating_rhel_systems_directly_with_windows_active_directory/managing-direct-connections-to-ad_integrating-rhel-systems-directly-with-active-directory):

```bash
realm deny --all
realm permit -g linux-admins@corp.example.com
realm list      # look at login-policy and permitted-groups
```

Test with a user in the group **and** a user outside it, before you close your root session.

## LDAP without Active Directory

`/etc/sssd/sssd.conf`:

```ini
[sssd]
services = nss, pam
domains = ldap.example.com

[domain/ldap.example.com]
id_provider = ldap
auth_provider = ldap
ldap_uri = ldaps://ldap.example.com:636
ldap_search_base = dc=example,dc=com
ldap_default_bind_dn = cn=readonly,dc=example,dc=com
ldap_default_authtok = <bind-password>
ldap_tls_reqcert = demand
ldap_tls_cacert = /etc/pki/tls/certs/internal-ca.crt
```

The file holds a password, so only root may read it. Then check the file and restart:

```bash
chmod 600 /etc/sssd/sssd.conf
sssctl config-check
systemctl restart sssd
```

Test the LDAP server itself. `-W` asks for the password, so it doesn't end up in your history:

```bash
ldapsearch -x -H ldaps://ldap.example.com \
  -D "cn=readonly,dc=example,dc=com" -W \
  -b "dc=example,dc=com" "(uid=testuser)" cn mail
```

## Samba file server with Winbind

In `/etc/samba/smb.conf`:

```ini
[global]
   workgroup = CORP
   realm = CORP.EXAMPLE.COM
   security = ADS
   idmap config * : backend = tdb
   idmap config * : range = 10000-999999
   idmap config CORP : backend = rid
   idmap config CORP : range = 2000000-2999999
```

- The line with `backend = tdb` [is required](https://wiki.samba.org/index.php/Idmap_config_rid). An older version of this page left it out
- The two ranges **must not overlap**
- **Don't change the ranges later.** Files on the disk then get the wrong owner

```bash
testparm -s
net ads join -U <join-account>
systemctl enable --now winbind
wbinfo -t                 # is the trust with the domain OK?
wbinfo --ping-dc          # does a domain controller answer?
net ads testjoin          # is the computer account still valid?
```

## Login doesn't work

Go from top to bottom. These commands only read, except `kinit`, which gets a ticket for you:

```bash
systemctl status sssd
sssctl domain-status corp.example.com     # online or offline? which server?
id someone@corp.example.com               # does Linux know the user?
chronyc tracking                          # is the clock right?
kinit someone@CORP.EXAMPLE.COM            # is the password right?
klist
journalctl -u sssd --since "1 hour ago"
```

| What you see | Likely cause |
|---|---|
| `domain-status` says offline | DNS, the network or a firewall |
| `id` works, but login is refused | The user isn't in an allowed group |
| `kinit` says "Clock skew too great" | The clock is wrong |
| `kinit` works, but login fails | Look at the SSSD log and the login policy |
| A new group isn't seen yet | Old data in the cache |

### Clear the cache

Start small. This refreshes one user:

```bash
sssctl cache-expire -u someone@corp.example.com
```

!!! warning "Remove the whole cache only if the domain is online"
    The cache also holds the saved passwords for offline login. If you remove it while the domain can't be reached, [nobody with a domain account can log in](https://sssd.io/troubleshooting/basics.html). Check `sssctl domain-status` first.

```bash
sssctl cache-remove       # asks before it stops and starts SSSD
```

There is no `-y` option. An older version of this page used it.

## Windows, for comparison

```powershell
# Is this computer in the domain? Which domain controller does it use?
(Get-CimInstance Win32_ComputerSystem).Domain
nltest /dsgetdc:corp.example.com
```

## Next

- [LDAP](../../../networking/protocols/ldap/index.md): ports and secure connections
