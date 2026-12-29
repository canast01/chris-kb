---
tags:
  - linux
  - security
description: "Control who can do what on Linux: file permissions, access lists, sudo, SELinux and AppArmor, and how to fix a denial safely."
---
# Linux — Access Control

<div class="kb-summary">
Give people and programs only the access they need, and fix a denial safely.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: down
p: "A program asks for a file"
a: "Do the file\npermissions allow it?" {shape: diamond}
b: "Do SELinux or\nAppArmor allow it?" {shape: diamond}
y: "Allowed"
n: "Denied"
p -> a
a -> b: "Yes"
a -> n: "No"
b -> y: "Yes"
b -> n: "No"
```

Both must say yes.

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** get approval, agree on a time, and check that you have a recent backup. Keep a second session open when you change `sudo`
- **Names:** replace anything in `<angle_brackets>` with your own value

## File Permissions

```bash
ls -l <file>
namei -l <full_path>
```

`namei` shows **every folder** on the way to the file. One closed folder is enough to block access.

```bash
chown <owner>:<group> <file>
chmod 640 <file>
```

| Number | Means | Use for |
|---|---|---|
| `640` | Owner writes, group reads | Settings files |
| `600` | Only the owner | Passwords and private keys |
| `750` | Owner writes, group opens | Program folders |
| `2770` | A shared folder. New files get the folder's group | Team folders |

Never use `chmod 777`: any account on the server could then change the file. And don't run `chmod -R` or `chown -R` on `/`, `/etc`, `/usr` or `/var`. That can break the server.

### Access for one more person

```bash
setfacl -m u:<user>:r <file>
getfacl <file>
```

A `+` at the end of the permissions in `ls -l` means that the file has an access list.

## sudo

See who can do what:

```bash
getent group wheel sudo
grep -rvE '^[[:space:]]*(#|$)' /etc/sudoers.d/
sudo -l -U <user>
```

Good rules:

- Give rights to **groups**, not to single people
- List the allowed commands with their full path. Blocking commands with `!` doesn't work, because people can get around it
- Don't allow programs that can start others as root: editors, `less`, `find`, `tar`, `rsync` and package managers
- A script in a sudo rule must belong to root, and so must its folder. Otherwise the user can change what it does
- Avoid `NOPASSWD`. If automation needs it, limit it to exact commands

For the steps, see [Give administrator rights](../../operations/procedures/index.md#give-administrator-rights).

## SELinux (RHEL and Rocky)

SELinux limits what each program can touch, even as root. Leave it on:

```bash
getenforce
```

It should say `Enforcing`.

### Fix an SELinux denial

1. Repeat the problem, then look for the denial right away:

    ```bash
    ausearch -m AVC,USER_AVC,SELINUX_ERR,USER_SELINUX_ERR -ts recent
    ausearch -m AVC -ts recent | audit2why
    ```

    No matches? Then it's probably not SELinux. Check the file permissions.

2. **Wrong label?** This is the most common cause, often after files were moved. Look first, then fix:

    ```bash
    restorecon -Rvn <folder>
    restorecon -Rv <folder>
    ```

3. **Files in an unusual place?** Tell SELinux what they are. This example is for a web server:

    ```bash
    semanage fcontext -a -t httpd_sys_content_t "<folder>(/.*)?"
    restorecon -Rv <folder>
    ```

4. **An unusual port?** Allow it for that type of service:

    ```bash
    semanage port -l | grep http_port_t
    semanage port -a -t http_port_t -p tcp <port>
    ```

5. **A feature that's off?** `audit2why` often names the setting. For example, to let a web server connect to other servers:

    ```bash
    setsebool -P httpd_can_network_connect on
    ```

Red Hat says **not to start with `audit2allow`**. It allows whatever was blocked, even if an attacker caused it.

Need more time to find the cause? Let only that one program through, and take it back afterwards:

```bash
semanage permissive -a <type>
semanage permissive -d <type>
```

Don't turn SELinux off for the whole server.

## AppArmor (Ubuntu)

```bash
aa-status
journalctl -k | grep 'apparmor="DENIED"'
```

If a program is blocked for no good reason, add the rule to its file in `/etc/apparmor.d/local/`, then load the profile again:

```bash
apparmor_parser -r /etc/apparmor.d/<profile>
```

To only log and not block for a while, use `aa-complain <profile>`. Go back with `aa-enforce <profile>`. Both are in `apparmor-utils`.

## Verify

Look for things that shouldn't be there:

```bash
awk -F: '$3 == 0 {print $1}' /etc/passwd
awk -F: '$2 == "" {print $1}' /etc/shadow
find / -xdev -type f -perm -0002 -ls
find / -xdev -type f -perm -4000 -ls
```

- The first shows accounts with full root rights. Only `root` should be there
- The second shows accounts without a password, and the third shows files that anyone can change. Both should be empty
- The fourth shows programs that run as their owner, often root. Compare it with last time

`-xdev` stays on one file system, so repeat the last two for `/home` and `/var` if they're separate.

## See also

- [Authentication](../authentication/index.md)
- [Hardening](../hardening/index.md)
- [Access list script](../../operations/scripts/index.md#list-who-has-access)
