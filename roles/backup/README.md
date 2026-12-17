# israelb014.baseline.backup

restic backups to a local repository, run by a systemd timer at 02:30 with retention 7 daily / 4 weekly / 6 monthly, plus a restore-test script.

## Supported platforms

Tested with Molecule (Docker, systemd) on every push and weekly:

| Ubuntu 24.04 | Debian 12 | Rocky Linux 9 |
|:---:|:---:|:---:|
| ✅ | ✅ | ✅ |

## Role variables

Defaults (`defaults/main.yml`):

```yaml
---
# Local restic repository (point at an NFS mount, S3, B2 or sftp in real life).
backup_restic_repository: /var/backups/restic
# Required. Keep it in Ansible Vault (see inventories/*/group_vars/all/vault.yml).
backup_restic_password: ""
backup_paths:
  - /etc
  - /home
  - /root
backup_exclude:
  - "*.tmp"
  - /home/*/.cache
backup_on_calendar: "*-*-* 02:30:00"
backup_keep_daily: 7
backup_keep_weekly: 4
backup_keep_monthly: 6
```

## Notes

`/usr/local/sbin/restic-backup` backs up, prunes and checks. `/usr/local/sbin/restic-restore-test` restores a canary file to a temp dir and compares it.
The password must come from Ansible Vault (`vault_backup_restic_password`).

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - role: israelb014.baseline.backup
```

## Testing

```bash
cd roles/backup
MOLECULE_DISTRO=rockylinux9 molecule test   # ubuntu2404 (default) | debian12 | rockylinux9
```

Molecule runs: syntax → create → converge → idempotence → testinfra verify (`molecule/default/tests/`).

## License

MIT
