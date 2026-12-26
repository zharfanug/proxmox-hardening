# proxmox-hardening

Ansible playbooks that harden a Proxmox VE host. Proxmox comes first:
a setting that breaks a Proxmox feature or costs noticeable performance
is left out.

Work in progress: there are no playbooks yet.

## Planned scope

- Proxmox VE 9 (Debian 13), single nodes and clusters, on a node that is
  already installed.
- **Check:** report what differs from the hardened state. Changes nothing.
- **Harden:** apply it one node at a time. The node is never rebooted for
  you; changes that need a restart are listed.

Not in scope: disk layout, storage, guests, and Proxmox's own cluster and
network configuration.

## License

[GNU AGPL-3.0](LICENSE)
