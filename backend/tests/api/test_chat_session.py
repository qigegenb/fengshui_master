"""AI 对话会话持久化与配额测试。

验证：
- 会话落 SQLite（重启不丢失）
- 配额逐次扣减
- 跨天自动重置配额
- 配额耗尽返回提示

LLM 调用通过 monkeypatch 打桩，不访问真实 API。
每个测试使用独立临时 DB（monkeypatch db.DB_PATH）。
"""

from datetime import date

import pytest
from fastapi.testclient import TestClient
from fengshui.api import db
from fengshui.api.main import app, _rate_log

client = TestClient(app)
HEADERS = {"X-API-Key": "dev-key-1"}


@pytest.fixture(autouse=True)
def tmp_db(tmp_path, monkeypatch):
    """独立临时 DB + 清除限流 + LLM 打桩。"""
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()
    monkeypatch.setattr(
        "fengshui.agent.ReportAgent.ask",
        lambda self, report, question: {"answer": "测试回复"},
    )
    _rate_log.clear()
    yield
    _rate_log.clear()


class TestChatSessionPersistence:
    """会话落库与配额扣减。"""

    def test_quota_decrements_across_calls(self):
        """同一会话两次调用，配额 3 → 2 → 1。"""
        resp1 = client.post("/api/v1/chat", json={"message": "你好"}, headers=HEADERS)
        assert resp1.status_code == 200
        data1 = resp1.json()
        assert data1["remaining_quota"] == 2

        resp2 = client.post(
            "/api/v1/chat",
            json={"message": "继续说", "session_id": data1["session_id"]},
            headers=HEADERS,
        )
        assert resp2.json()["remaining_quota"] == 1

    def test_session_saved_to_db(self):
        """调用后会话（消息 + 配额）持久化到 SQLite。"""
        resp = client.post("/api/v1/chat", json={"message": "你好"}, headers=HEADERS)
        sid = resp.json()["session_id"]

        session = db.load_chat_session(sid)
        assert session is not None
        assert session["quota"] == 2
        assert session["quota_date"] == date.today().isoformat()
        assert len(session["messages"]) == 2  # user + assistant
        assert session["messages"][0] == {"role": "user", "content": "你好"}

    def test_db_roundtrip(self):
        """db.save/load 直接往返。"""
        db.save_chat_session(
            "s_rt", [{"role": "user", "content": "x"}], {"k": 1}, 2, "2026-07-30"
        )
        session = db.load_chat_session("s_rt")
        assert session["messages"] == [{"role": "user", "content": "x"}]
        assert session["context"] == {"k": 1}
        assert session["quota"] == 2
        assert session["quota_date"] == "2026-07-30"
        assert db.load_chat_session("not_exist") is None


class TestChatQuota:
    """配额规则。"""

    def test_quota_reset_on_new_day(self):
        """昨天的会话今天再用，配额重置为 3 后扣 1。"""
        db.save_chat_session(
            "s_old", [{"role": "user", "content": "x"}], {}, 0, "2000-01-01"
        )
        resp = client.post(
            "/api/v1/chat",
            json={"message": "新的一天", "session_id": "s_old"},
            headers=HEADERS,
        )
        assert resp.json()["remaining_quota"] == 2

    def test_quota_exhausted(self):
        """当天配额耗尽，返回提示且不再扣减。"""
        today = date.today().isoformat()
        db.save_chat_session("s_zero", [], {}, 0, today)
        resp = client.post(
            "/api/v1/chat",
            json={"message": "hi", "session_id": "s_zero"},
            headers=HEADERS,
        )
        data = resp.json()
        assert data["remaining_quota"] == 0
        assert "已用完" in data["reply"]
        # 配额不会被扣成负数
        assert db.load_chat_session("s_zero")["quota"] == 0
