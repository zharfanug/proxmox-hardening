# Check

Compares Proxmox VE 9 hosts with the hardened state and changes nothing.
Needs ansible-core 2.18 or newer on the control host, and root SSH (or a
user with sudo) on the nodes.

```sh
cp -r inventories/example inventories/mine   # edit the hosts
ansible-playbook -i inventories/mine/hosts.yml playbooks/check.yml
```

`HARDENING REPORT` at the end lists every item that is not ok:

| Status | Meaning |
|---|---|
| differs | it is there, but not as wanted |
| missing | the package or file is not there |
| off | optional and off, not a fault (the Proxmox firewall, see [firewall.md](firewall.md)) |
| failed | it could not be checked |

`PH_REPORT_JSON=<file>` also writes the report as JSON.

## What is checked

| Item | What |
|---|---|
| package, file, mode | packages, the hardening's own files (content, owner, mode), permissions of the cron folders |
| ssh | what sshd really uses: keys only, root by key, login limits, no X11 |
| sysctl, module | kernel settings and blocked modules in effect now |
| login | password quality, lockout after 5 failed logins for 15 minutes, password history |
| service | SSH, time sync, AppArmor, firewall service, fail2ban, auditd, daily update check |
| host | root has an SSH key, post-quantum key exchange first, AppArmor, CPU mitigations, clock in sync, no automatic updates, Proxmox firewall |

The values are in `roles/hardening/vars/main.yml`. Many settings show up
twice: once for the file that makes it permanent, once for the value in
effect. A host that gets the same value from another file is only
"missing" the file.

## Left at the Proxmox default

These are often hardened, but Proxmox features need them: SSH port 22,
root login by key, SSH forwarding (live migration), IP forwarding,
reverse path filter, IPv6, SysRq, and the `squashfs`, `udf`,
`usb-storage`, `sctp` and `thunderbolt` modules.

## Settings

| Variable | Default | Meaning |
|---|---|---|
| `ph_fail2ban_ignoreip` | `[]` | addresses fail2ban must never ban, besides localhost and the cluster nodes |
| `ph_firewall_management` | `[]` | networks for the optional [firewall](firewall.md) playbook |
