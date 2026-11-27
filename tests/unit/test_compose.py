"""docker-compose.yml: service, health check, dan kebijakan keamanan dasar."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
COMPOSE = yaml.safe_load((ROOT / "docker-compose.yml").read_text(encoding="utf-8"))
SERVICES = COMPOSE["services"]


def test_p1_services_exact():
    assert set(SERVICES) == {"postgres", "redis", "api", "worker-cpu"}


def test_pinned_major_versions():
    assert SERVICES["postgres"]["image"].startswith("postgres:16")
    assert SERVICES["redis"]["image"].startswith("redis:7")


def test_every_service_has_healthcheck():
    for name, svc in SERVICES.items():
        hc = svc.get("healthcheck")
        assert hc and hc.get("test"), f"{name} tanpa healthcheck"
        for key in ("interval", "timeout", "retries"):
            assert key in hc, f"{name}: healthcheck.{key} hilang"


def test_dependencies_wait_for_healthy():
    for name in ("api", "worker-cpu"):
        deps = SERVICES[name]["depends_on"]
        for dep in ("postgres", "redis"):
            assert deps[dep]["condition"] == "service_healthy", f"{name} -> {dep}"


def test_db_and_redis_ports_loopback_only():
    for name in ("postgres", "redis"):
        for port in SERVICES[name]["ports"]:
            assert str(port).startswith("127.0.0.1:"), f"{name} terbuka ke luar: {port}"


def test_api_bind_defaults_to_loopback():
    port = str(SERVICES["api"]["ports"][0])
    assert "${API_BIND:-127.0.0.1}" in port


def test_no_hardcoded_secrets():
    env = SERVICES["postgres"]["environment"]
    pw = str(env["POSTGRES_PASSWORD"])
    assert pw.startswith("${POSTGRES_PASSWORD:?"), "password wajib dari .env, tanpa default"


def test_services_restart_policy_and_log_rotation():
    for name, svc in SERVICES.items():
        assert svc.get("restart") == "unless-stopped", name
        assert svc["logging"]["options"]["max-size"], name


def test_named_volumes_for_data():
    assert {"pgdata", "redisdata"} <= set(COMPOSE["volumes"])
    # Data Postgres memakai named volume (bukan bind mount Windows).
    assert SERVICES["postgres"]["volumes"][0].startswith("pgdata:")
