# proxmox-hardening

Ansible playbooks that harden a Proxmox VE host. Proxmox comes first:
a setting that breaks a Proxmox feature or costs noticeable performance
is left out.

Tested on a single node; not yet on a cluster with several nodes.

## Scope

- Proxmox VE 9 (Debian 13), single nodes and clusters, on a node that is
  already installed.
- **Check:** report what differs from the hardened state. Changes nothing.
- **Harden:** apply it one node at a time, then check. The node is never
  rebooted.
- **Firewall** (optional): turn on the Proxmox firewall for the networks you
  list.

```sh
ansible-playbook -i <inventory> playbooks/check.yml
ansible-playbook -i <inventory> playbooks/harden.yml
```

See [check](docs/check.md), [harden](docs/harden.md) and
[firewall](docs/firewall.md).

Not in scope: disk layout, storage, guests, and Proxmox's own cluster and
network configuration.

## License

[GNU AGPL-3.0](LICENSE)
