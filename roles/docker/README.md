# israelb014.baseline.docker

Docker CE from the official Docker repository, json-file log rotation, live-restore, and admins added to the `docker` group.

## Supported platforms

Tested with Molecule (Docker, systemd) on every push and weekly:

| Ubuntu 24.04 | Debian 12 | Rocky Linux 9 |
|:---:|:---:|:---:|
| ✅ | ✅ | ✅ |

## Role variables

Defaults (`defaults/main.yml`):

```yaml
---
docker_packages:
  - docker-ce
  - docker-ce-cli
  - containerd.io
  - docker-buildx-plugin
  - docker-compose-plugin
# Users added to the docker group. Defaults to every admin from the users role.
docker_users: "{{ users_admins | default([]) | map(attribute='name') | list }}"
docker_log_max_size: 10m
docker_log_max_file: 3
docker_daemon_extra: {}
docker_arch_map:
  x86_64: amd64
  aarch64: arm64
```

## Notes

Membership of the `docker` group is root-equivalent; only list trusted admins in `docker_users`.

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - role: israelb014.baseline.docker
```

## Testing

```bash
cd roles/docker
MOLECULE_DISTRO=rockylinux9 molecule test   # ubuntu2404 (default) | debian12 | rockylinux9
```

Molecule runs: syntax → create → converge → idempotence → testinfra verify (`molecule/default/tests/`).

## License

MIT
