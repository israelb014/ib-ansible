# israelb014.baseline.users

Admin accounts from a list: SSH keys (exclusive), an `ibadmins` group, a sudo drop-in validated with `visudo`, root password locked, departed users removed.

## Supported platforms

Tested with Molecule (Docker, systemd) on every push and weekly:

| Ubuntu 24.04 | Debian 12 | Rocky Linux 9 |
|:---:|:---:|:---:|
| ✅ | ✅ | ✅ |

## Role variables

Defaults (`defaults/main.yml`):

```yaml
---
# Group that every admin joins. ssh_hardening allows only this group to log in.
users_admin_group: ibadmins
# Admin accounts:
#   - name: alice
#     comment: Alice Example
#     ssh_keys:
#       - ssh-ed25519 AAAA... alice@laptop
users_admins: []
# Accounts to remove (home directories are removed too).
users_removed: []
users_shell: /bin/bash
# Admins log in with keys only (no password), so sudo must not ask for one.
users_sudo_nopasswd: true
# Lock root's password so root can't log in with a password anywhere (console included).
users_lock_root_password: true
```

## Notes

Passwords of admin accounts are locked: access is by SSH key only. Put a user in `users_removed` to revoke access (account, home and keys are removed).

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - role: israelb014.baseline.users
```

## Testing

```bash
cd roles/users
MOLECULE_DISTRO=rockylinux9 molecule test   # ubuntu2404 (default) | debian12 | rockylinux9
```

Molecule runs: syntax → create → converge → idempotence → testinfra verify (`molecule/default/tests/`).

## License

MIT
