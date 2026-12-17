# israelb014.baseline.auto_updates

Automatic security-only updates: unattended-upgrades on Debian/Ubuntu, dnf-automatic (`upgrade_type = security`) on Rocky.

## Supported platforms

Tested with Molecule (Docker, systemd) on every push and weekly:

| Ubuntu 24.04 | Debian 12 | Rocky Linux 9 |
|:---:|:---:|:---:|
| ✅ | ✅ | ✅ |

## Role variables

Defaults (`defaults/main.yml`):

```yaml
---
# Security updates only.
auto_updates_security_only: true
# Reboot automatically when an update requires it (Debian/Ubuntu only).
auto_updates_reboot: false
auto_updates_reboot_time: "04:00"
# Packages that must never be upgraded automatically.
auto_updates_blacklist: []
```

## Notes

Automatic reboots are off by default (`auto_updates_reboot`).

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - role: israelb014.baseline.auto_updates
```

## Testing

```bash
cd roles/auto_updates
MOLECULE_DISTRO=rockylinux9 molecule test   # ubuntu2404 (default) | debian12 | rockylinux9
```

Molecule runs: syntax → create → converge → idempotence → testinfra verify (`molecule/default/tests/`).

## License

MIT
