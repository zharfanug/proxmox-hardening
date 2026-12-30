# Harden

Applies the hardening to Proxmox VE 9 hosts, one node at a time, and runs
the [check](check.md) afterwards. Running it again changes nothing that is
already right. It never reboots, and never touches guests, storage or the
network configuration.

```sh
ansible-playbook -i inventories/mine/hosts.yml playbooks/harden.yml
```

Before the first run:

- Put **your own** SSH key in root's `authorized_keys`: password logins over
  SSH are turned off. On a cluster the file also holds the nodes' keys, so
  "root has an SSH key" alone doesn't prove yours is there.
- Put your management addresses in `ph_fail2ban_ignoreip`, or 5 failed
  logins ban them.
- Run the check first to see what will change.

The node needs a working apt repository. Nothing is upgraded or removed.

## If something goes wrong

SSH and login changes are undone by the host itself after 5 minutes, unless
Ansible could log in again. If the playbook stops at "Log in again", wait 5
minutes, then log in as before.

## What changes for you

| What | After |
|---|---|
| SSH | root by key only, no passwords |
| Web login | still by password; 5 failures from one address ban it for an hour (longer each time, 7 days at most) |
| Other PAM users | locked for 15 minutes after 5 failures (`faillock --user <name> --reset` unlocks); root is never locked |
| New passwords | at least 14 characters with upper and lower case, a digit and a symbol; not one of the last 24 |
| Shells | closed after 60 idle minutes |
| cron | only root can have a crontab |

Unban an address: `fail2ban-client unban <address>`.

After adding a cluster node, run it again on all nodes, so that fail2ban
knows the new one.

## Cost

auditd watches files only, but having it on adds about 0.08 µs to every
system call on the host (0.18 to 0.26 µs, measured on a virtual node): below
1 % of a CPU core at 100,000 calls per second.

The Proxmox firewall is not turned on, see [firewall.md](firewall.md).
