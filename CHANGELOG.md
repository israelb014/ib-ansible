# Changelog

## v1.0.0 — 2026-12-17

First release of the `israelb014.baseline` collection.

### Roles
- **base** — hostname, Asia/Jerusalem timezone, locale, baseline packages, chrony.
- **users** — admins from a list with SSH keys, sudo drop-in (validated with `visudo`), root password locked, removed users purged.
- **ssh_hardening** — keys only, no root login, `AllowGroups`, modern KEX/ciphers/MACs, login banner, config validated with `sshd -t`.
- **firewall** — default deny; UFW on Debian/Ubuntu, firewalld on Rocky; SSH plus variable ports and source-restricted rules.
- **fail2ban** — `sshd` jail on the systemd journal, banning through UFW / firewalld.
- **auto_updates** — security-only unattended-upgrades / dnf-automatic.
- **monitoring** — node_exporter (checksum-verified) as a hardened systemd service with its own user.
- **docker** — Docker CE from the official repo, json-file log rotation, admins in the `docker` group.
- **backup** — restic local repo, systemd timer at 02:30, retention 7 daily / 4 weekly / 6 monthly, restore-test script.

### Playbooks and inventories
- `site.yml` (everything) and `hardening.yml` (security roles only).
- `staging` and `production` inventories with group_vars and an Ansible Vault-encrypted restic password.

### CI
- ansible-lint (production profile), yamllint, syntax check with a CI-generated vault password.
- Molecule (Docker, systemd) for every role plus a full-site scenario on Ubuntu 24.04, Debian 12 and Rocky Linux 9: converge, idempotence, testinfra verify.
- Tag-triggered release that builds the collection tarball and attaches it to the GitHub Release.
