---
tags:
  - linux
  - operations
description: "Step-by-step Linux tasks: add a user, give sudo rights, set the network, add a disk, grow a volume, set time servers, send logs and add a service."
---
# Linux Operations — Procedures

<div class="kb-summary">
Everyday Linux tasks, step by step, with a way to check each one.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: right
a: "Check the server"
b: "Make one change"
c: "Verify"
d: "Write it down"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** get approval, agree on a time, and check that you have a recent backup
- **Names:** replace anything in `<angle_brackets>` with your own value

## Add a User

If the server uses Active Directory or LDAP, add the person **there**, not here. See [Directory integration](../../directory-integration/index.md).

1. Check that the name is free:

    ```bash
    getent passwd <user>
    ```

    No output means it's free.

2. Make the account and set a first password:

    ```bash
    useradd -m -s /bin/bash -c "<full_name>" <user>
    passwd <user>
    ```

3. Make the person choose a new password at the first login:

    ```bash
    chage -d 0 <user>
    ```

4. Check it:

    ```bash
    id <user>
    ```

### When someone leaves

Lock the account **and** expire it. Locking only stops the password, so an SSH key would still work:

```bash
usermod -L -e 1 <user>
pgrep -u <user> -a
```

The second command shows what still runs as that person. Keep their files until the owner agrees to delete them.

## Give Administrator Rights

Members of `wheel` (RHEL and Rocky) or `sudo` (Ubuntu) can do everything:

```bash
usermod -aG wheel <user>    # RHEL and Rocky
usermod -aG sudo <user>     # Ubuntu
```

Don't forget `-a`. Without it, the person is **removed from all their other groups**.

To allow only a few commands:

1. Open a new file with `visudo`, which checks it for mistakes. Don't use a dot in the name, or sudo skips the file:

    ```bash
    visudo -f /etc/sudoers.d/<name>
    ```

2. List exactly what's allowed:

    ```text
    <user> ALL=(root) /usr/bin/systemctl restart <service>
    ```

3. Check it:

    ```bash
    visudo -c
    sudo -l -U <user>
    ```

Some commands give full root rights in a hidden way: editors, `less`, `tar`, `rsync` and package managers. See [Access control](../../security/access-control/index.md).

## Set a Fixed IP Address

!!! danger "You can cut yourself off"
    Use the console, not SSH, if you can.

### RHEL and Rocky

```bash
nmcli connection show
nmcli connection modify <connection> ipv4.method manual \
  ipv4.addresses <address>/<prefix> ipv4.gateway <gateway> \
  ipv4.dns "<dns1> <dns2>"
nmcli connection up <connection>
```

Don't run `nmcli connection down` over SSH: you lose the session before `up` can run.

### Ubuntu

Edit the file in `/etc/netplan/`, then try it:

```bash
netplan try
```

If you don't confirm within two minutes, Ubuntu goes back to the old settings.

### Check it

```bash
ip -br address
ip route
getent hosts <server_name>
```

## Add a Disk

1. Find the new disk. Compare the size and serial number with your request:

    ```bash
    lsblk -o NAME,SIZE,TYPE,FSTYPE,SERIAL,MOUNTPOINTS
    ```

    On RHEL 8, use `MOUNTPOINT`.

2. Make sure it's empty. **Any output means there's something on it, so stop:**

    ```bash
    wipefs -n /dev/<new_disk>
    ```

3. Make a volume and a file system:

    ```bash
    pvcreate /dev/<new_disk>
    vgcreate <group> /dev/<new_disk>
    lvcreate -n <volume> -l 100%FREE <group>
    mkfs.xfs /dev/<group>/<volume>
    ```

    If a command warns that it found an old signature or file system, answer **no** and check the disk again.

4. Add it to `/etc/fstab`. With `nofail`, the server still starts if the disk is missing:

    ```text
    /dev/<group>/<volume>  <folder>  xfs  defaults,nofail  0 0
    ```

5. Check the file **before** the next restart, then mount it:

    ```bash
    mkdir -p <folder>
    findmnt --verify
    systemctl daemon-reload
    mount <folder>
    findmnt <folder>
    ```

For a network share, also add `_netdev`. For a plain disk without LVM, use its `UUID=` from `lsblk -f`, because names like `/dev/sdb` can change.

## Grow a File System

It can stay in use.

1. Is there free space in the volume group? Look at `VFree`:

    ```bash
    vgs
    ```

2. If not, add a disk. Check that it's empty first, as above:

    ```bash
    pvcreate /dev/<new_disk>
    vgextend <group> /dev/<new_disk>
    ```

3. Grow the volume and the file system together:

    ```bash
    lvextend -r -L +<size>G /dev/<group>/<volume>
    df -hT <folder>
    ```

Without `-r`, only the volume grows and `df` shows the old size. XFS can't be made smaller again, so grow it in steps.

If you made an existing virtual disk larger, Linux must see the new size first:

```bash
echo 1 > /sys/class/block/<disk>/device/rescan
pvresize /dev/<disk>
```

If LVM is on a partition, make the partition larger before `pvresize`. `growpart` does that.

## Set the Time Servers

RHEL, Rocky and many Ubuntu servers use chrony. Ubuntu 24.04 and older use `systemd-timesyncd` by default. Check which one runs, and never run both:

```bash
systemctl is-active chronyd chrony systemd-timesyncd
```

For chrony, edit `/etc/chrony.conf` (Ubuntu: `/etc/chrony/chrony.conf`). Use at least three servers:

```text
server <time_server_1> iburst
server <time_server_2> iburst
server <time_server_3> iburst
```

```bash
systemctl restart chronyd    # Ubuntu: chrony
chronyc sources
chronyc tracking
```

The server in use has a `*` in front. A server in an Active Directory domain should use the domain's time.

!!! warning "Don't make the clock jump on a database or cluster server"
    `chronyc makestep` fixes the time at once. Stop the application first, and ask its owner.

## Send Logs to a Central Server

1. Make `/etc/rsyslog.d/90-central.conf`. The queue keeps logs while the central server is away:

    ```text
    *.* action(type="omfwd" target="<log_server>" port="514" protocol="tcp"
               action.resumeRetryCount="-1" queue.type="LinkedList"
               queue.filename="central" queue.maxDiskSpace="1g" queue.saveOnShutdown="on")
    ```

2. Check the file, restart, and send a test:

    ```bash
    rsyslogd -N1
    systemctl restart rsyslog
    logger "log test from $(hostname)"
    ```

3. Look for the test message on the central server.

This sends logs as plain text. Outside a trusted network, use [TLS](https://www.rsyslog.com/doc/tutorials/tls.html).

## Add Your Own Service

1. Make `/etc/systemd/system/<service>.service`:

    ```ini
    [Unit]
    Description=<what_it_does>
    After=network-online.target
    Wants=network-online.target

    [Service]
    User=<service_user>
    ExecStart=<full_path_to_program>
    Restart=on-failure
    RestartSec=5

    [Install]
    WantedBy=multi-user.target
    ```

2. Check and start it:

    ```bash
    systemd-analyze verify /etc/systemd/system/<service>.service
    systemctl daemon-reload
    systemctl enable --now <service>
    systemctl status <service>
    ```

Don't run it as root. To change a service that came with a package, use `systemctl edit <service>`, so that updates don't overwrite your change.

## Set Up SSH Keys

1. On **your own computer**, make a key and protect it with a passphrase:

    ```bash
    ssh-keygen -t ed25519
    ```

2. Copy the public part to the server:

    ```bash
    ssh-copy-id <user>@<server>
    ```

3. Test it in a **new** window before you change anything else.

To turn off passwords after that, see [Authentication](../../security/authentication/index.md#turn-off-password-logins).

## Verify

- The check at the end of each task gave the right answer
- The change still works after the next restart
- The application's owner is happy, and the change is written down

## See also

- [Runbooks](../runbooks/index.md)
- [Health checks](../health-checks/index.md)
- [CLI reference](../cli-reference/index.md)
