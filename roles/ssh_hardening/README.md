# israelb014.baseline.ssh_hardening

Hardens OpenSSH: keys only, no root login, `AllowGroups`, modern KEX / ciphers / MACs (etm only), login banner.

## Supported platforms

Tested with Molecule (Docker, systemd) on every push and weekly:

| Ubuntu 24.04 | Debian 12 | Rocky Linux 9 |
|:---:|:---:|:---:|
| ✅ | ✅ | ✅ |

## Role variables

Defaults (`defaults/main.yml`):

```yaml
---
ssh_hardening_port: 22
# Only members of these groups may log in over SSH.
ssh_hardening_allow_groups:
  - ibadmins
ssh_hardening_permit_root_login: "no"
ssh_hardening_password_authentication: false
ssh_hardening_max_auth_tries: 3
ssh_hardening_login_grace_time: 30
ssh_hardening_client_alive_interval: 300
ssh_hardening_client_alive_count_max: 2
ssh_hardening_allow_tcp_forwarding: "no"
ssh_hardening_x11_forwarding: "no"
# Algorithms supported by OpenSSH on Ubuntu 24.04, Debian 12 and Rocky 9.
ssh_hardening_kex_algorithms:
  - curve25519-sha256
  - curve25519-sha256@libssh.org
  - diffie-hellman-group18-sha512
  - diffie-hellman-group16-sha512
ssh_hardening_ciphers:
  - chacha20-poly1305@openssh.com
  - aes256-gcm@openssh.com
  - aes128-gcm@openssh.com
  - aes256-ctr
  - aes192-ctr
  - aes128-ctr
ssh_hardening_macs:
  - hmac-sha2-512-etm@openssh.com
  - hmac-sha2-256-etm@openssh.com
  - umac-128-etm@openssh.com
ssh_hardening_banner_text: |
  ************************************************************************
  Authorized access only. All activity on this system is logged and
  monitored. Disconnect now if you are not an authorized user.
  ************************************************************************
```

## Notes

Settings live in `/etc/ssh/sshd_config.d/00-ib-hardening.conf` and are validated with `sshd -t` before sshd is reloaded, so a bad value can never lock you out.

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - role: israelb014.baseline.ssh_hardening
```

## Testing

```bash
cd roles/ssh_hardening
MOLECULE_DISTRO=rockylinux9 molecule test   # ubuntu2404 (default) | debian12 | rockylinux9
```

Molecule runs: syntax → create → converge → idempotence → testinfra verify (`molecule/default/tests/`).

## License

MIT
