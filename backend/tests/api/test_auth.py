"""API Key 认证测试。

覆盖 FS_ENV 严格模式：
- production：空 key / 错 key 一律 401，合法 key 放行
- development：空 key 放行（本地调试不受影响）
"""

import pytest
from fastapi.testclient import TestClient
from fengshui.api.main import app, _rate_log

client = TestClient(app)

FORTUNE_REQ = {"birth_time": "1990-05-15 14:30", "is_male": True}


@pytest.fixture(autouse=True)
def clear_rate_limit():
    """每个测试前清除限流记录。"""
    _rate_log.clear()
    yield
    _rate_log.clear()


class TestProductionAuth:
    """FS_ENV=production 严格模式。"""

    def test_empty_key_rejected(self, monkeypatch):
        monkeypatch.setenv("FS_ENV", "production")
        resp = client.post("/api/v1/fortune/daily", json=FORTUNE_REQ)
        assert resp.status_code == 401

    def test_wrong_key_rejected(self, monkeypatch):
        monkeypatch.setenv("FS_ENV", "production")
        resp = client.post(
            "/api/v1/fortune/daily",
            json=FORTUNE_REQ,
            headers={"X-API-Key": "wrong-key"},
        )
        assert resp.status_code == 401

    def test_valid_key_accepted(self, monkeypatch):
        monkeypatch.setenv("FS_ENV", "production")
        resp = client.post(
            "/api/v1/fortune/daily",
            json=FORTUNE_REQ,
            headers={"X-API-Key": "dev-key-1"},
        )
        assert resp.status_code == 200

    def test_custom_keys_accepted(self, monkeypatch):
        """FS_API_KEYS 自定义白名单生效。"""
        monkeypatch.setenv("FS_ENV", "production")
        monkeypatch.setenv("FS_API_KEYS", "weapp-prod-key,tt-prod-key")
        resp = client.post(
            "/api/v1/fortune/daily",
            json=FORTUNE_REQ,
            headers={"X-API-Key": "tt-prod-key"},
        )
        assert resp.status_code == 200
        # 默认 dev key 已不在白名单
        resp2 = client.post(
            "/api/v1/fortune/daily",
            json=FORTUNE_REQ,
            headers={"X-API-Key": "dev-key-1"},
        )
        assert resp2.status_code == 401


class TestDevelopmentAuth:
    """FS_ENV=development 宽松模式（默认）。"""

    def test_empty_key_allowed(self, monkeypatch):
        monkeypatch.setenv("FS_ENV", "development")
        resp = client.post("/api/v1/fortune/daily", json=FORTUNE_REQ)
        assert resp.status_code == 200

    def test_wrong_key_rejected(self, monkeypatch):
        """开发模式下带错 key 同样拒绝。"""
        monkeypatch.setenv("FS_ENV", "development")
        resp = client.post(
            "/api/v1/fortune/daily",
            json=FORTUNE_REQ,
            headers={"X-API-Key": "wrong-key"},
        )
        assert resp.status_code == 401
