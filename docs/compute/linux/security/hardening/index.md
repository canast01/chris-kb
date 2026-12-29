---
tags:
  - linux
  - security
description: "Harden a Linux server: measure it against the CIS benchmark, remove unused services, set the firewall and kernel options, and watch for changes."
---
# Linux — Hardening

<div class="kb-summary">
Measure first, then close the gaps that matter most.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: down
a: "Remove what you don't use"
b: "Install updates"
c: "Limit remote access"
d: "Compare with a benchmark"
e: "Watch for changes"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`, and console access
- **Changes:** try every change on a test server with your application. Some settings break things
- **Names:** replace anything in `<angle_brackets>` with your own value

## The Most Important Steps

1. Run a version that [still gets fixes](../../operations/common-issues/index.md#support-dates), and [install them](../../operations/install-upgrade/index.md).
2. Allow [SSH with keys only](../authentication/index.md#turn-off-password-logins).
3. Turn on the firewall, and open only what's needed.
4. Remove services you don't use.
5. Leave [SELinux or AppArmor](../access-control/index.md) on.
6. Send the [logs to another server](../../operations/procedures/index.md#send-logs-to-a-central-server), where an attacker can't delete them.

## Remove What You Don't Use

What listens on the network?

```bash
ss -tulpn
systemctl list-unit-files --type=service --state=enabled
```

For each one, find its owner. If nobody needs it:

```bash
systemctl disable --now <service>
```

## Turn On the Firewall

!!! danger "Allow SSH before you turn it on"
    Otherwise you lock yourself out. If SSH uses another port, allow that port.

RHEL and Rocky:

```bash
systemctl enable --now firewalld
firewall-cmd --permanent --add-service=<service>
firewall-cmd --reload
firewall-cmd --list-all
```

The default zone already allows SSH. Remove what you don't need, such as `cockpit`, with `--remove-service`.

Ubuntu:

```bash
ufw allow <port>/tcp
ufw allow OpenSSH && ufw enable
ufw status verbose
```

Now log in from a **new** window. Containers can open ports past these rules, so check from another computer too.

## Compare with a Benchmark

The CIS benchmarks are lists of safe settings. Level 1 is a good start. These commands only **measure**.

RHEL (here version 9):

```bash
dnf install openscap-scanner scap-security-guide
oscap xccdf eval --profile xccdf_org.ssgproject.content_profile_cis_server_l1 \
  --report /root/cis-report.html /usr/share/xml/scap/ssg/content/ssg-rhel9-ds.xml
```

It ends with code `2` if some rules fail. That's normal, and not an error.

Ubuntu, with Ubuntu Pro:

```bash
pro enable usg
apt install usg
usg audit cis_level1_server
```

Fix the results in small steps. Both tools can fix everything at once, but that can break your application, and there's **no undo**. Do that only on a new server that you're building.

## Kernel Settings

RHEL and Ubuntu already have safe values for many of these. Make `/etc/sysctl.d/90-local.conf`:

```text
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.default.accept_redirects = 0
net.ipv6.conf.all.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0
net.ipv4.conf.all.accept_source_route = 0
net.ipv4.tcp_syncookies = 1
kernel.dmesg_restrict = 1
```

```bash
sysctl --system
sysctl net.ipv4.conf.all.accept_redirects
```

Don't copy `net.ipv4.ip_forward = 0` from a benchmark to a server that runs containers, a VPN or routing. Its network stops working.

## Mount Options

`nodev`, `nosuid` and `noexec` on `/tmp` and `/dev/shm` make some attacks harder. `noexec` also breaks some installers, so test it.

Some lists also say to block `squashfs`. Don't do that on Ubuntu: snap packages need it.

## Watch for Changes

**Audit log.** RHEL and Rocky have it on. To record changes to accounts and rights, make `/etc/audit/rules.d/50-local.rules`:

```text
-w /etc/passwd -p wa -k accounts
-w /etc/shadow -p wa -k accounts
-w /etc/sudoers -p wa -k admin
-w /etc/sudoers.d/ -p wa -k admin
-w /etc/ssh/sshd_config.d/ -p wa -k ssh
```

```bash
augenrules --load
auditctl -l
ausearch -k accounts -ts today -i
```

**File check.** AIDE tells you which system files changed. On RHEL and Rocky:

```bash
dnf install aide
aide --init
mv /var/lib/aide/aide.db.new.gz /var/lib/aide/aide.db.gz
aide --check
```

Start on a clean server, and keep a copy of the database somewhere else. After each update, check the changes and make a new database.

## Verify

```bash
getenforce                 # Ubuntu: aa-status
sshd -T | grep -E '^(permitrootlogin|passwordauthentication)'
sysctl --system
```

- From another computer, only the ports you expect are open
- The application works, also after a restart
- The benchmark result is saved with its date, with a reason for each rule you skipped

## See also

- [Access control](../access-control/index.md)
- [Authentication](../authentication/index.md)
- [Encryption](../encryption/index.md)
