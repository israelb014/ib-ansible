"""Verify the docker role."""

import json


def test_docker_running(host):
    svc = host.service("docker")
    assert svc.is_enabled
    assert svc.is_running
    assert host.package("docker-ce").is_installed
    assert host.package("docker-compose-plugin").is_installed


def test_log_rotation(host):
    cfg = json.loads(host.file("/etc/docker/daemon.json").content_string)
    assert cfg["log-driver"] == "json-file"
    assert cfg["log-opts"] == {"max-size": "10m", "max-file": "3"}
    assert host.check_output("docker info --format '{{.LoggingDriver}}'") == "json-file"


def test_user_in_docker_group(host):
    assert "docker" in host.user("deploy").groups
    assert host.run("runuser -u deploy -- docker version --format '{{.Server.Version}}'").rc == 0


def test_repo_is_official(host):
    if host.system_info.distribution == "rocky":
        assert host.file("/etc/yum.repos.d/docker-ce-stable.repo").contains("download.docker.com")
    else:
        assert host.file("/etc/apt/sources.list.d/docker.list").contains("https://download.docker.com/linux/")
