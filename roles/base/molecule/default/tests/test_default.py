"""Verify the base role."""


def _family(host):
    return "redhat" if host.system_info.distribution in ("rocky", "redhat", "centos", "almalinux") else "debian"


def test_packages(host):
    assert host.exists("curl")  # curl or curl-minimal on Rocky
    for pkg in ["git", "htop", "rsync", "vim" if _family(host) == "debian" else "vim-enhanced", "chrony", "jq"]:
        if pkg == "vim-enhanced":
            assert host.package("vim-enhanced").is_installed or host.package("vim-minimal").is_installed
            continue
        assert host.package(pkg).is_installed, pkg


def test_timezone(host):
    assert host.file("/etc/localtime").linked_to.endswith("Asia/Jerusalem")
    if _family(host) == "debian":
        assert host.file("/etc/timezone").content_string.strip() == "Asia/Jerusalem"
    assert host.check_output("date +%Z") in ("IST", "IDT")


def test_locale(host):
    path = "/etc/default/locale" if _family(host) == "debian" else "/etc/locale.conf"
    assert host.file(path).contains("LANG=en_US.UTF-8")
    assert "en_US.utf8" in host.check_output("locale -a").replace("UTF-8", "utf8")


def test_chrony_running(host):
    svc = host.service("chrony" if _family(host) == "debian" else "chronyd")
    assert svc.is_enabled
    assert svc.is_running
    conf = "/etc/chrony/chrony.conf" if _family(host) == "debian" else "/etc/chrony.conf"
    assert host.file(conf).contains("pool pool.ntp.org iburst")
    opts = "/etc/default/chrony" if _family(host) == "debian" else "/etc/sysconfig/chronyd"
    assert host.file(opts).contains("-x")
