"""Verify the ssh_hardening role via the effective sshd configuration (sshd -T)."""

import pytest

MULTI = {"allowgroups", "allowusers", "denygroups", "denyusers"}


@pytest.fixture(scope="module")
def sshd(host):
    out = host.check_output("sshd -T -C user=alice,host=example.com,addr=192.0.2.10")
    cfg = {}
    for line in out.splitlines():
        key, _, value = line.partition(" ")
        # sshd -T prints list keywords (allowgroups, ...) once per value
        cfg[key] = f"{cfg[key]} {value}" if key in cfg and key in MULTI else value
    return cfg


def test_no_password_or_root_login(sshd):
    assert sshd["passwordauthentication"] == "no"
    assert sshd["permitrootlogin"] == "no"
    assert sshd["kbdinteractiveauthentication"] == "no"
    assert sshd["permitemptypasswords"] == "no"
    assert sshd["authenticationmethods"] == "publickey"


def test_allowed_groups(sshd):
    assert sshd["allowgroups"].split() == ["ibadmins", "ops"]


def test_modern_crypto(sshd):
    assert sshd["ciphers"].split(",")[0] == "chacha20-poly1305@openssh.com"
    assert "cbc" not in sshd["ciphers"]
    assert all(m.endswith("-etm@openssh.com") for m in sshd["macs"].split(","))
    assert "diffie-hellman-group1-sha1" not in sshd["kexalgorithms"]
    assert sshd["kexalgorithms"].split(",")[0] == "curve25519-sha256"


def test_limits_and_forwarding(sshd):
    assert sshd["maxauthtries"] == "3"
    assert sshd["x11forwarding"] == "no"
    assert sshd["allowtcpforwarding"] == "no"
    assert sshd["allowagentforwarding"] == "no"


def test_banner(host, sshd):
    assert sshd["banner"] == "/etc/issue.net"
    assert host.file("/etc/issue.net").contains("Authorized access only")


def test_sshd_running_and_listening(host):
    name = "sshd" if host.system_info.distribution == "rocky" else "ssh"
    assert host.service(name).is_running
    assert host.service(name).is_enabled
    assert host.socket("tcp://0.0.0.0:22").is_listening
    assert host.run("sshd -t").rc == 0
