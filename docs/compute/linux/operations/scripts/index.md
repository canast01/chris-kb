---
tags:
  - linux
  - operations
description: "Three small read-only Bash scripts: check disk space, report updates and restarts on many servers, and list who has access."
---
# Linux — Scripts

<div class="kb-summary">
Three read-only Bash scripts for checking your servers.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: right
l: "servers.txt"
s: "Script on your\nadmin computer"
h: "Each server,\nover SSH"
r: "Report"
l -> s
s -> h: "asks"
h -> s: "answers"
s -> r
```

!!! note "What was checked"
    The syntax and the logic were tested with sample data. The scripts weren't run on real servers, so try them on a test server first. They change nothing.

## Before you begin

- **Access:** an SSH key for the servers. The second and third scripts need no root rights, but show more with them
- **Changes:** none. These scripts only read
- **Names:** replace anything in `<angle_brackets>` with your own value

## Check Disk Space

Shows file systems that are at or over a limit. The exit code is `0` if all is well, `1` if one is too full, and `2` if the check itself failed.

```bash
#!/usr/bin/env bash
# disk-check.sh [limit in percent]
limit=${1:-80}
if ! list=$(df -P -x tmpfs -x devtmpfs -x squashfs); then
  echo "df failed" >&2
  exit 2
fi
awk -v limit="$limit" '
  NR > 1 && $5 + 0 >= limit { print $5, $6; bad = 1 }
  END { exit bad + 0 }' <<< "$list"
```

`df` can hang if a network share is gone. If that happens, add `-l` to check only local disks.

### Run it every hour

A systemd timer keeps the result in the log. Save the script as `/usr/local/bin/disk-check.sh`, owned by root, and make these two files:

```ini
# /etc/systemd/system/disk-check.service
[Service]
Type=oneshot
ExecStart=/usr/local/bin/disk-check.sh 80
```

```ini
# /etc/systemd/system/disk-check.timer
[Timer]
OnCalendar=hourly
Persistent=true

[Install]
WantedBy=timers.target
```

```bash
chmod 755 /usr/local/bin/disk-check.sh
systemctl daemon-reload
systemctl enable --now disk-check.timer
systemctl list-timers disk-check.timer
```

If a disk is too full, the service shows up in `systemctl --failed`, where your monitoring can see it.

## Report Updates and Restarts

Put one server name on each line of `servers.txt`.

```bash
#!/usr/bin/env bash
# patch-report.sh servers.txt
[ -r "$1" ] || { echo "usage: $0 servers.txt" >&2; exit 2; }
echo "server,system,kernel,days_up,restart_needed,failed_services"
while IFS= read -r host || [ -n "$host" ]; do
  case $host in ''|\#*) continue ;; esac
  ssh -o BatchMode=yes -o ConnectTimeout=5 "$host" bash -s <<'REMOTE' || echo "$host,NO ANSWER,,,,"
. /etc/os-release
days=$(awk '{ print int($1 / 86400) }' /proc/uptime)
if [ "$ID" = ubuntu ]; then
  if [ -e /run/reboot-required ]; then restart=yes; else restart=no; fi
else
  out=$(dnf needs-restarting -r 2>&1 < /dev/null); code=$?
  case "$code:$out" in
    0:*) restart=no ;;
    1:*"Reboot is required"*) restart=yes ;;
    *) restart=unknown ;;
  esac
fi
failed=$(systemctl --failed --no-legend --plain | wc -l)
echo "$(hostname -s),$ID $VERSION_ID,$(uname -r),$days,$restart,$((failed))"
REMOTE
done < "$1"
```

A server that doesn't answer shows `NO ANSWER`, so it isn't mistaken for a healthy one. `unknown` means that the restart check didn't work there.

## List Who Has Access

Run this on the server, as root.

```bash
#!/usr/bin/env bash
# access-list.sh
echo "== Accounts that can log in"
getent passwd | awk -F: '$7 !~ /(nologin|false|sync|shutdown|halt)$/ { print $1, $7 }'
echo "== Accounts with full root rights. Only root should be here"
getent passwd | awk -F: '$3 == 0 { print $1 }'
echo "== Members of the administrator groups"
getent group wheel sudo
echo "== Extra sudo rules"
grep -rvE '^[[:space:]]*(#|$)' /etc/sudoers.d/
echo "== SSH keys"
getent passwd | while IFS=: read -r user _ _ _ _ home _; do
  [ -s "$home/.ssh/authorized_keys" ] && echo "$user $(grep -cvE '^[[:space:]]*(#|$)' "$home/.ssh/authorized_keys")"
done
```

People from Active Directory may not be in the first list, because SSSD doesn't list everyone by default. Use `realm list` to see who may log in.

## Verify

1. Compare the result for one server with what you see when you check it by hand.
2. Add a server name that doesn't exist. The report should say `NO ANSWER`.

## See also

- [Health checks](../health-checks/index.md)
- [Procedures](../procedures/index.md)
- [Access control](../../security/access-control/index.md)
