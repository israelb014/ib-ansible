# ib-ansible runbook

All commands run from a clone of this repo with the collection available
(`ansible-galaxy collection install -r requirements.yml` and either the released
collection or `scripts/link-collection.sh` + `export ANSIBLE_COLLECTIONS_PATH=$PWD/collections`).
`INV=inventories/production/hosts.yml` and the vault password file is `~/.vault-pass`.

---

## 1. Onboard a new server

1. Make sure you can reach it as a sudo-capable user with your key:
   `ssh deploy@<ip> sudo true`
2. Add it to the inventory (`inventories/production/hosts.yml`), under `servers`
   and, if it runs containers, under `docker_hosts`. Open a PR.
3. Dry run first, limited to the new host:
   ```bash
   ansible-playbook israelb014.baseline.site -i $INV --vault-password-file ~/.vault-pass \
     --limit web-3.example.net --check --diff
   ```
4. Apply:
   ```bash
   ansible-playbook israelb014.baseline.site -i $INV --vault-password-file ~/.vault-pass --limit web-3.example.net
   ```
5. Verify **from a second terminal before closing the first one** (SSH settings changed):
   - `ssh israel@<ip>` works with your key; `ssh root@<ip>` and password logins are refused.
   - `sudo ufw status verbose` (or `sudo firewall-cmd --list-all`) shows default deny.
   - `curl -s http://<ip>:9100/metrics | head` from the Prometheus host.
   - `sudo systemctl list-timers restic-backup.timer` shows the next 02:30 run.
6. Run it again: the second run must report `changed=0`.

## 2. Revoke a user

1. In `group_vars/all/main.yml` remove the user from `users_admins` **and** add
   the name to `users_removed`:
   ```yaml
   users_removed: [alice]
   ```
2. Apply only the users role to every host (fast, no other changes):
   ```bash
   ansible-playbook israelb014.baseline.hardening -i $INV --vault-password-file ~/.vault-pass --tags users
   ```
3. Verify: `ansible all -i $INV -b -m ansible.builtin.command -a "id alice"` fails on every host.
4. Kill live sessions: `ansible all -i $INV -b -m ansible.builtin.command -a "pkill -KILL -u alice"` (ignore "no process" errors).
5. Rotate anything the user knew: the restic password (section 3a) and shared app secrets.
6. After one release cycle, remove the name from `users_removed`.

## 3. Restore from restic

On the server, as root. The environment file holds the repo path and password file:

```bash
set -a; . /etc/restic/restic.env; set +a
restic snapshots                                  # pick a snapshot ID (or use "latest")
restic ls latest /etc/nginx                       # look before you restore
restic restore latest --target /tmp/restore --include /etc/nginx
diff -r /tmp/restore/etc/nginx /etc/nginx         # inspect, then copy back what you need
```

- Full file system restore to a new server: onboard it (section 1), copy the
  restic repository over, then `restic restore <id> --target /`.
- Prove backups are restorable at any time: `sudo /usr/local/sbin/restic-restore-test`.
- Integrity check: `restic check --read-data-subset=10%`.

### 3a. Rotate the restic password

```bash
set -a; . /etc/restic/restic.env; set +a
restic key add            # enter the new password
restic key list           # note the old key ID
```
Then update the vault (`ansible-vault edit inventories/production/group_vars/all/vault.yml`),
apply the backup role, and finally `restic key remove <old-id>`.

## 4. Unban an IP (fail2ban)

```bash
sudo fail2ban-client status sshd                  # list banned IPs
sudo fail2ban-client set sshd unbanip 203.0.113.7
```

Across the fleet:

```bash
ansible all -i $INV -b -m ansible.builtin.command -a "fail2ban-client set sshd unbanip 203.0.113.7"
```

To stop it happening again (office/VPN egress IP), add it to `fail2ban_ignoreip`
in group_vars and apply the hardening playbook.

## 5. Locked out of SSH

The sshd drop-in is validated with `sshd -t` before reload, so a bad config is not
applied. If keys or `AllowGroups` are wrong, use the provider console, then:

```bash
rm /etc/ssh/sshd_config.d/00-ib-hardening.conf && systemctl reload ssh   # sshd on Rocky
```
Fix the inventory and re-run the playbook.
