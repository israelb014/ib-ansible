# israelb014.baseline.fail2ban

fail2ban with an `sshd` jail reading the systemd journal and banning through UFW or firewalld.

## Supported platforms

Tested with Molecule (Docker, systemd) on every push and weekly:

| Ubuntu 24.04 | Debian 12 | Rocky Linux 9 |
|:---:|:---:|:---:|
| ✅ | ✅ | ✅ |

## Role variables

Defaults (`defaults/main.yml`):

```yaml
---
fail2ban_ssh_port: "{{ ssh_hardening_port | default(22) }}"
fail2ban_bantime: 1h
fail2ban_findtime: 10m
fail2ban_maxretry: 5
# Never ban these (space separated CIDRs), e.g. your office or VPN range.
fail2ban_ignoreip: []
# How bans are enforced; matches the firewall role per OS family.
fail2ban_banaction: "{{ 'ufw' if ansible_facts['os_family'] == 'Debian' else 'firewallcmd-rich-rules' }}"
```

## Notes

Unban an IP: `fail2ban-client set sshd unbanip <ip>` (see docs/RUNBOOK.md).

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - role: israelb014.baseline.fail2ban
```

## Testing

```bash
cd roles/fail2ban
MOLECULE_DISTRO=rockylinux9 molecule test   # ubuntu2404 (default) | debian12 | rockylinux9
```

Molecule runs: syntax → create → converge → idempotence → testinfra verify (`molecule/default/tests/`).

## License

MIT
