# israelb014.baseline.base

Baseline OS settings: hostname, timezone (Asia/Jerusalem), locale, baseline packages and chrony time sync.

## Supported platforms

Tested with Molecule (Docker, systemd) on every push and weekly:

| Ubuntu 24.04 | Debian 12 | Rocky Linux 9 |
|:---:|:---:|:---:|
| ✅ | ✅ | ✅ |

## Role variables

Defaults (`defaults/main.yml`):

```yaml
---
# Hostname to set. Empty string leaves the current hostname alone.
base_hostname: ""
base_timezone: Asia/Jerusalem
base_locale: en_US.UTF-8
# Packages installed on every server (in addition to the OS-specific ones in vars/).
base_packages:
  - ca-certificates
  - curl
  - git
  - htop
  - less
  - rsync
  - tar
  - unzip
  - vim
base_packages_extra: []
# NTP pools for chrony.
base_chrony_pools:
  - pool.ntp.org
# Set to false where the clock must not be adjusted (containers, some VMs): chronyd
# then runs with -x and only reports offsets.
base_chrony_control_clock: true
```

## Notes

The `/etc/localtime` symlink and `/etc/timezone` are managed directly so the role also works in containers.
Set `base_chrony_control_clock: false` inside containers (chrony then runs with `-x`).

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - role: israelb014.baseline.base
```

## Testing

```bash
cd roles/base
MOLECULE_DISTRO=rockylinux9 molecule test   # ubuntu2404 (default) | debian12 | rockylinux9
```

Molecule runs: syntax → create → converge → idempotence → testinfra verify (`molecule/default/tests/`).

## License

MIT
