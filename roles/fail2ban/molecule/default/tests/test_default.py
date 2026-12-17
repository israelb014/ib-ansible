"""Verify the fail2ban role."""


def test_fail2ban_running(host):
    svc = host.service("fail2ban")
    assert svc.is_enabled
    assert svc.is_running


def test_sshd_jail_active(host):
    out = host.check_output("fail2ban-client status")
    assert "sshd" in out
    jail = host.check_output("fail2ban-client status sshd")
    assert "Currently banned" in jail
    assert host.check_output("fail2ban-client get sshd maxretry") == "5"
    assert "192.0.2.0/24" in host.check_output("fail2ban-client get sshd ignoreip")


def test_jail_config(host):
    f = host.file("/etc/fail2ban/jail.d/ib-sshd.local")
    assert f.contains("backend = systemd")
    assert f.contains("bantime  = 1h")
