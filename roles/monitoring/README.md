# israelb014.baseline.monitoring

Prometheus node_exporter as a hardened systemd service under its own system user, listening on `:9100`.

## Supported platforms

Tested with Molecule (Docker, systemd) on every push and weekly:

| Ubuntu 24.04 | Debian 12 | Rocky Linux 9 |
|:---:|:---:|:---:|
| ✅ | ✅ | ✅ |

## Role variables

Defaults (`defaults/main.yml`):

```yaml
---
monitoring_node_exporter_version: 1.13.1
monitoring_node_exporter_listen: ":9100"
monitoring_node_exporter_user: node_exporter
# Extra flags, e.g. ["--collector.systemd"].
monitoring_node_exporter_flags:
  - --collector.systemd
  - --collector.processes
monitoring_node_exporter_arch_map:
  x86_64: amd64
  aarch64: arm64
```

## Notes

The release tarball is verified against the upstream `sha256sums.txt` before it is installed.

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - role: israelb014.baseline.monitoring
```

## Testing

```bash
cd roles/monitoring
MOLECULE_DISTRO=rockylinux9 molecule test   # ubuntu2404 (default) | debian12 | rockylinux9
```

Molecule runs: syntax → create → converge → idempotence → testinfra verify (`molecule/default/tests/`).

## License

MIT
