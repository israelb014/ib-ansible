"""Verify the auto_updates role (security updates only)."""


def test_auto_updates(host):
    if host.system_info.distribution == "rocky":
        assert host.package("dnf-automatic").is_installed
        conf = host.file("/etc/dnf/automatic.conf")
        assert conf.contains("upgrade_type = security")
        assert conf.contains("apply_updates = yes")
        assert host.service("dnf-automatic.timer").is_enabled
    else:
        assert host.package("unattended-upgrades").is_installed
        conf = host.file("/etc/apt/apt.conf.d/50unattended-upgrades").content_string
        assert "-security" in conf
        assert "-updates" not in conf
        assert 'Automatic-Reboot "false"' in conf
        dump = host.check_output("apt-config dump")
        assert 'APT::Periodic::Unattended-Upgrade "1";' in dump
        assert host.service("apt-daily-upgrade.timer").is_enabled
        dry = host.run("unattended-upgrade --dry-run --debug 2>&1")
        assert dry.rc == 0, dry.stdout
        assert "Allowed origins are:" in dry.stdout
