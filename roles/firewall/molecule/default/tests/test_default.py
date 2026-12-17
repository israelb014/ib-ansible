"""Verify the firewall role (UFW on Debian/Ubuntu, firewalld on Rocky)."""


def _is_rocky(host):
    return host.system_info.distribution == "rocky"


def test_firewall_active_default_deny(host):
    if _is_rocky(host):
        assert host.check_output("firewall-cmd --state") == "running"
        assert host.check_output("firewall-cmd --get-default-zone") == "public"
        target = host.check_output("firewall-cmd --permanent --zone=public --get-target")
        assert target in ("default", "REJECT", "DROP")  # "default" == reject unmatched traffic
    else:
        out = host.check_output("ufw status verbose")
        assert "Status: active" in out
        assert "Default: deny (incoming), allow (outgoing)" in out


def test_ssh_and_variable_ports_open(host):
    if _is_rocky(host):
        ports = host.check_output("firewall-cmd --zone=public --list-ports").split()
        assert {"22/tcp", "443/tcp", "51820/udp"} <= set(ports)
        services = host.check_output("firewall-cmd --zone=public --list-services").split()
        assert "cockpit" not in services
        assert "dhcpv6-client" not in services
        rich = host.check_output("firewall-cmd --zone=public --list-rich-rules")
        assert 'source address="10.0.0.5/32"' in rich
        assert 'port port="9100"' in rich
    else:
        out = host.check_output("ufw status")
        assert "22/tcp" in out
        assert "LIMIT" in out
        assert "443/tcp" in out
        assert "51820/udp" in out
        assert "9100/tcp" in out
        assert "10.0.0.5" in out
