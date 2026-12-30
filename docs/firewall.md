# Proxmox firewall (optional)

The check reports a firewall that is off as `off`, not as a fault. Turning it
on is your choice: it applies to **the whole cluster** and drops everything
coming in to the nodes, except

- cluster traffic between the nodes, and ping,
- SSH, web interface and consoles from the node's own network and from
  `ph_firewall_management`.

Anything else the nodes serve (NFS, monitoring agents, ...) needs a rule
first: *Datacenter > Firewall*. Guests that already have their own firewall
switched on, in their options and on the network card, get filtered from then on.

```yaml
# inventory
ph_firewall_management:
  - 192.0.2.0/24
```

```sh
ansible-playbook -i inventories/mine/hosts.yml playbooks/firewall.yml
```

Put every node of the cluster in the inventory. The playbook

1. stops if the address you connect from is not in `ph_firewall_management`,
2. adds the networks to the IP set `management` (none is removed),
3. turns the firewall on, and tests a new SSH login and the web interface on
   every node. If one fails, the firewall is turned off again after 5 minutes.

Turn it off: `pvesh set /cluster/firewall/options --enable 0` on any node.
