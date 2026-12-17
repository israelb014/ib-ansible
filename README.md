# ib-ansible — `israelb014.baseline`

[![lint](https://github.com/israelb014/ib-ansible/actions/workflows/lint.yml/badge.svg)](https://github.com/israelb014/ib-ansible/actions/workflows/lint.yml)
[![molecule](https://github.com/israelb014/ib-ansible/actions/workflows/molecule.yml/badge.svg)](https://github.com/israelb014/ib-ansible/actions/workflows/molecule.yml)
[![release](https://github.com/israelb014/ib-ansible/actions/workflows/release.yml/badge.svg)](https://github.com/israelb014/ib-ansible/actions/workflows/release.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**An Ansible collection that takes a fresh Linux server to a hardened, monitored, backed-up baseline in one command — and proves it on three distributions on every push.**

Nine focused roles (base, users, SSH hardening, firewall, fail2ban, automatic security updates, node_exporter, Docker, restic backups), two playbooks, staging/production inventories with Ansible Vault, and a 30-job Molecule matrix that converges each role in a real systemd container, re-runs it to prove idempotence, and verifies the result with testinfra.

## Tested OS matrix

Every role, plus a full-site scenario, on every push to `main` and weekly:

| Scenario | Ubuntu 24.04 | Debian 12 | Rocky Linux 9 |
|---|:---:|:---:|:---:|
| base · users · ssh_hardening · firewall · fail2ban | ✅ | ✅ | ✅ |
| auto_updates · monitoring · docker · backup | ✅ | ✅ | ✅ |
| **site** (all roles + Vault) | ✅ | ✅ | ✅ |

Each cell = `converge` → `idempotence` (second run must report zero changes) → `verify` (testinfra).

## Run it against a server in 3 commands

```bash
ansible-galaxy collection install git+https://github.com/israelb014/ib-ansible.git,v1.0.0
scripts/make-vault.sh inventories/production/group_vars/all/vault.yml ~/.vault-pass   # new restic password, encrypted
ansible-playbook israelb014.baseline.site -i inventories/production/hosts.yml --vault-password-file ~/.vault-pass
```

(Run the last two from a clone of this repo after putting your hosts and SSH keys in `inventories/production/`. Use `israelb014.baseline.hardening` for the security-only subset.)

## Architecture

```mermaid
flowchart LR
  subgraph repo["ib-ansible (collection israelb014.baseline)"]
    inv["inventories/<br/>staging · production<br/>group_vars + Vault"]
    site["playbooks/site.yml"]
    hard["playbooks/hardening.yml"]
    subgraph roles["roles/"]
      base[base] --> users[users] --> ssh[ssh_hardening] --> fw[firewall] --> f2b[fail2ban]
      f2b --> au[auto_updates] --> mon[monitoring] --> bak[backup]
      dock[docker]
    end
  end
  inv --> site & hard
  site --> roles
  hard --> users
  site -->|docker_hosts only| dock
  roles -->|SSH| server[("Ubuntu 24.04 /<br/>Debian 12 /<br/>Rocky 9 server")]
  server -->|:9100/metrics| prom[(Prometheus)]
  server -->|02:30 timer| restic[(restic repo)]

  subgraph ci["GitHub Actions"]
    lint["lint.yml<br/>ansible-lint production · yamllint<br/>syntax + vault decrypt"]
    mol["molecule.yml<br/>10 scenarios × 3 distros<br/>converge · idempotence · verify"]
    rel["release.yml<br/>tag v* → collection tarball"]
  end
  repo --> ci
```

## What this demonstrates

- **Reusable configuration management** packaged as a versioned Galaxy collection with FQCN roles, `meta/runtime.yml`, and a release pipeline that attaches the built tarball to each GitHub Release.
- **Security hardening done safely**: sshd config validated with `sshd -t`, sudoers validated with `visudo`, default-deny firewall on both UFW and firewalld, fail2ban on the journal, security-only auto updates, root password locked.
- **Cross-distro engineering**: one interface, OS-specific vars and tasks for the Debian and RedHat families (apt/dnf, UFW/firewalld, unattended-upgrades/dnf-automatic, ssh/sshd service names).
- **Test-driven infrastructure**: Molecule + Docker with real systemd, an idempotence gate, and testinfra assertions — sshd effective values, firewall rules, fail2ban running, node_exporter answering on `:9100/metrics`, and a restic snapshot existing after a backup is triggered and restored.
- **Secrets hygiene**: Ansible Vault for the restic password; CI generates a fresh vault password on every run and only encrypted example files are committed.
- **Supply-chain care**: node_exporter tarballs verified against upstream SHA-256 sums, Docker from its signed official repo, pinned tool versions, pinned action SHAs, Dependabot.
- **Operations**: [docs/RUNBOOK.md](docs/RUNBOOK.md) covers onboarding a server, revoking a user, restoring from restic and unbanning an IP.

## Repository layout

```
roles/<role>/{defaults,handlers,tasks,templates,vars,meta,molecule}/  + README.md
playbooks/site.yml, hardening.yml
inventories/{staging,production}/{hosts.yml,group_vars/}
molecule/site/                 full-site scenario (all roles + Vault)
scripts/make-vault.sh          generate vault password + encrypted restic password
scripts/link-collection.sh     use this checkout as israelb014.baseline without installing
```

## Develop and test locally

```bash
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt
ansible-galaxy collection install -r requirements.yml -p collections && scripts/link-collection.sh
export ANSIBLE_COLLECTIONS_PATH=$PWD/collections
ansible-lint && yamllint -s .
(cd roles/firewall && MOLECULE_DISTRO=rockylinux9 molecule test)
scripts/make-vault.sh molecule/site/group_vars/all/vault.yml .vault-pass && molecule test -s site
```

## Related projects

- [ib-status](https://github.com/israelb014/ib-status) — the uptime monitor (FastAPI, worker, Postgres, Helm, Terraform)
- [ib-gitops](https://github.com/israelb014/ib-gitops) — Argo CD GitOps platform for ib-status on Kubernetes

## License

[MIT](LICENSE)
