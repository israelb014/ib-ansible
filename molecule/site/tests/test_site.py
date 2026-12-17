"""End-to-end checks of playbooks/site.yml on one host."""

import json


def _rocky(host):
    return host.system_info.distribution == "rocky"


def test_admin_and_root(host):
    assert "ibadmins" in host.user("israel").groups
    assert "docker" in host.user("israel").groups
    assert host.check_output("getent shadow root").split(":")[1].startswith(("!", "*"))


def test_sshd_hardened(host):
    cfg = dict(line.split(" ", 1) for line in host.check_output("sshd -T").splitlines() if " " in line)
    assert cfg["passwordauthentication"] == "no"
    assert cfg["permitrootlogin"] == "no"
    assert cfg["allowgroups"] == "ibadmins"


def test_firewall(host):
    if _rocky(host):
        assert host.check_output("firewall-cmd --state") == "running"
        assert "22/tcp" in host.check_output("firewall-cmd --zone=public --list-ports")
    else:
        out = host.check_output("ufw status verbose")
        assert "Status: active" in out
        assert "deny (incoming)" in out


def test_fail2ban_and_updates(host):
    assert host.service("fail2ban").is_running
    assert "sshd" in host.check_output("fail2ban-client status")
    timer = "dnf-automatic.timer" if _rocky(host) else "apt-daily-upgrade.timer"
    assert host.service(timer).is_enabled


def test_node_exporter(host):
    out = host.check_output(
        "python3 -c \"import urllib.request;"
        "print(urllib.request.urlopen('http://127.0.0.1:9100/metrics', timeout=5).read().decode())\""
    )
    assert "node_exporter_build_info" in out


def test_docker(host):
    assert host.service("docker").is_running
    assert host.check_output("docker info --format '{{.LoggingDriver}}'") == "json-file"


def test_backup_with_vault_password(host):
    pw = host.file("/etc/restic/password")
    assert len(pw.content_string) == 48  # hex(24) generated into the vault by make-vault.sh
    assert host.run("systemctl start restic-backup.service").rc == 0
    env = "set -a; . /etc/restic/restic.env; set +a; "
    assert len(json.loads(host.check_output(env + "restic snapshots --json"))) >= 1
    assert host.run("/usr/local/sbin/restic-restore-test").rc == 0


def test_timezone(host):
    assert host.file("/etc/localtime").linked_to.endswith("Asia/Jerusalem")
