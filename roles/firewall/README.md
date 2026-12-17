# israelb014.baseline.firewall

Default-deny inbound firewall: UFW on Debian/Ubuntu, firewalld on Rocky Linux. SSH is always allowed (rate-limited on UFW) plus the ports you list.

## Supported platforms

Tested with Molecule (Docker, systemd) on every push and weekly:

| Ubuntu 24.04 | Debian 12 | Rocky Linux 9 |
|:---:|:---:|:---:|
| ✅ | ✅ | ✅ |

## Role variables

Defaults (`defaults/main.yml`):

```yaml
---
firewall_enabled: true
# Port SSH listens on (kept open so you never lock yourself out).
firewall_ssh_port: "{{ ssh_hardening_port | default(22) }}"
# Extra ports to open to everyone, e.g. [80, 443].
firewall_allowed_tcp_ports: []
firewall_allowed_udp_ports: []
# Ports open only to a source network, e.g. node_exporter to the Prometheus host:
#   - { port: 9100, proto: tcp, source: 10.0.0.5/32 }
firewall_allowed_from: []
```

## Notes

`firewall_allowed_from` adds source-restricted rules (UFW `from` rules / firewalld rich rules), e.g. node_exporter only from the Prometheus server.

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - role: israelb014.baseline.firewall
```

## Testing

```bash
cd roles/firewall
MOLECULE_DISTRO=rockylinux9 molecule test   # ubuntu2404 (default) | debian12 | rockylinux9
```

Molecule runs: syntax → create → converge → idempotence → testinfra verify (`molecule/default/tests/`).

## License

MIT
