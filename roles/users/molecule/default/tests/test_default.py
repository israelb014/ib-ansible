"""Verify the users role."""


def test_admin_group_and_users(host):
    assert host.group("ibadmins").exists
    for name in ("alice", "bob"):
        user = host.user(name)
        assert user.exists
        assert "ibadmins" in user.groups
        assert user.shell == "/bin/bash"
        assert user.password.startswith("!")  # key-only login


def test_authorized_keys_exclusive(host):
    keys = host.file("/home/alice/.ssh/authorized_keys")
    assert keys.exists
    assert keys.user == "alice"
    assert oct(keys.mode) == "0o600"
    lines = [line for line in keys.content_string.splitlines() if line and not line.startswith("#")]
    assert len(lines) == 1
    assert lines[0].endswith("alice@example")


def test_sudo_dropin(host):
    f = host.file("/etc/sudoers.d/90-ib-admins")
    assert f.exists
    assert oct(f.mode) == "0o440"
    assert f.contains("%ibadmins ALL=(ALL:ALL) NOPASSWD: ALL")
    assert host.run("visudo -c").rc == 0
    # The Rocky container image has no working PAM account stack for local
    # users (no sssd), so ask sudo for the policy only on Debian/Ubuntu.
    if host.system_info.distribution != "rocky":
        assert "NOPASSWD" in host.check_output("sudo -l -U alice")


def test_root_password_locked(host):
    shadow = host.check_output("getent shadow root").split(":")[1]
    assert shadow.startswith(("!", "*"))


def test_revoked_user_removed(host):
    assert not host.user("mallory").exists
    assert not host.file("/home/mallory").exists
