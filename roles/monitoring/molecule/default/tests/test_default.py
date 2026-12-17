"""Verify the monitoring role (node_exporter)."""

import time


def test_dedicated_user(host):
    user = host.user("node_exporter")
    assert user.exists
    assert user.shell in ("/usr/sbin/nologin", "/sbin/nologin")
    assert user.uid < 1000


def test_service(host):
    svc = host.service("node_exporter")
    assert svc.is_enabled
    assert svc.is_running
    proc = host.check_output("ps -o user= -C node_exporter")
    assert proc.strip() == "node_exporter"


def test_metrics_endpoint(host):
    cmd = (
        "python3 -c \"import urllib.request;"
        "print(urllib.request.urlopen('http://127.0.0.1:9100/metrics', timeout=5).read().decode())\""
    )
    for _ in range(10):
        res = host.run(cmd)
        if res.rc == 0:
            break
        time.sleep(1)
    assert res.rc == 0, res.stderr
    assert "node_exporter_build_info" in res.stdout
    assert "node_cpu_seconds_total" in res.stdout
    assert host.socket("tcp://0.0.0.0:9100").is_listening or host.socket("tcp://:::9100").is_listening
