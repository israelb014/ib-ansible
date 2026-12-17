"""Verify the backup role: timer, retention and a real backup + restore test."""

import json

ENV = "set -a; . /etc/restic/restic.env; set +a; "


def test_secrets_protected(host):
    pw = host.file("/etc/restic/password")
    assert pw.exists
    assert oct(pw.mode) == "0o600"
    assert pw.user == "root"
    assert oct(host.file("/etc/restic").mode) == "0o700"


def test_timer_schedule(host):
    timer = host.service("restic-backup.timer")
    assert timer.is_enabled
    assert timer.is_running
    assert "OnCalendar=*-*-* 02:30:00" in host.file("/etc/systemd/system/restic-backup.timer").content_string


def test_retention_policy(host):
    script = host.file("/usr/local/sbin/restic-backup")
    assert script.contains("--keep-daily 7 --keep-weekly 4 --keep-monthly 6")


def test_backup_creates_snapshot_and_restores(host):
    run = host.run("systemctl start restic-backup.service")
    assert run.rc == 0, host.check_output("journalctl -u restic-backup.service --no-pager | tail -40")
    snaps = json.loads(host.check_output(ENV + "restic snapshots --json"))
    assert len(snaps) >= 1
    assert "ib-ansible" in snaps[-1]["tags"]
    restore = host.run("/usr/local/sbin/restic-restore-test")
    assert restore.rc == 0, restore.stdout + restore.stderr
    assert "restore test OK" in restore.stdout
